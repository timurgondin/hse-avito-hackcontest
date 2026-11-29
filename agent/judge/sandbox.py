"""Запуск и компиляция процессов судьи, время, память и ограничение вывода."""
from __future__ import annotations

import hashlib
import os
import resource
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from agent.config import (CXX_COMPAT, CXXFLAGS, OUT_LIMIT, POLL_MAX_DELAY, POLL_START_DELAY,
                          default_cxx, default_python, judge_build_dir, judge_tle_margin)


CXX = default_cxx()


PYTHON = default_python()
# Окружение тест-системы: `/usr/bin/python3 -B solution.py` с PYTHONINTMAXSTRDIGITS=0 и LANG=C.UTF-8.
# Лимита Python в 4300 цифр там нет, поэтому падение на длинном числе в системе не RE. Те же переменные
# получают решения, генераторы и валидаторы.
CONTEST_ENV = {**os.environ, "PYTHONINTMAXSTRDIGITS": "0", "LANG": "C.UTF-8"}
TOOL_ENV = CONTEST_ENV
if hasattr(sys, "set_int_max_str_digits"):  # checker работает в процессе агента
    sys.set_int_max_str_digits(0)
BUILD = judge_build_dir()

# Python-решения запускаем через обёртку: эталон задачи 9 вызывает sys.set_int_max_str_digits, которого нет
# до Python 3.10. На старом интерпретаторе обёртка подставляет пустую функцию, на новом ничего не меняет.
_PYTHON_BOOTSTRAP = "\n".join((
    "import os, runpy, sys",
    "if not hasattr(sys, 'set_int_max_str_digits'):",
    "    sys.set_int_max_str_digits = lambda _limit: None",
    "_path = sys.argv[1]",
    "sys.argv = [_path, *sys.argv[2:]]",
    "sys.path.insert(0, os.path.dirname(_path))",
    "runpy.run_path(_path, run_name='__main__')",
))

TLE_MARGIN = judge_tle_margin()
HACKS = {"WA", "RE", "TLE"}

# Большой стек детям (как на Codeforces), чтобы глубокая рекурсия не давала ложных RE.
# Цена: стек-оверфлоу, который сработал бы в тест-системе с маленьким стеком, мы не увидим.
try:
    _soft, _hard = resource.getrlimit(resource.RLIMIT_STACK)
    resource.setrlimit(resource.RLIMIT_STACK, (_hard, _hard))
except (ValueError, OSError):
    pass
# Без core dump: иначе упавшее решение ~1 с пишет core (apport на Ubuntu) и вместо RE ловит таймаут.
# Именно 1 байт, а не 0: при pipe-core_pattern ядро игнорирует 0, а на 1 не запускает helper вовсе.
try:
    resource.setrlimit(resource.RLIMIT_CORE, (1, resource.getrlimit(resource.RLIMIT_CORE)[1]))
except (ValueError, OSError):
    pass

_RSS_UNIT = 1 if sys.platform == "darwin" else 1024  # ru_maxrss: байты на macOS, КиБ на Linux
_PROC = os.path.exists("/proc/self/status")


def _hwm_mb(pid: int) -> float | None:
    """Linux: пиковый RSS текущего образа процесса (VmHWM), без примеси памяти родителя."""
    try:
        with open(f"/proc/{pid}/status", "rb") as f:
            for line in f:
                if line.startswith(b"VmHWM:"):
                    return int(line.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def _mem_mb(ru_maxrss: int, hwm: float | None) -> float | None:
    # На Linux ru_maxrss ребёнка >= пик RSS родителя: ядро переносит его через exec. Поэтому ru_maxrss
    # верим, только если он больше пика родителя; иначе берём VmHWM, который ловили, пока процесс жил.
    child = ru_maxrss * _RSS_UNIT / 2**20
    parent = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * _RSS_UNIT / 2**20
    vals = [x for x in (child if child > parent else None, hwm) if x is not None]
    return max(vals) if vals else None  # None = меньше пика родителя, точнее не знаем


@dataclass
class Run:
    status: str      # OK / RE / TLE (сняли по таймауту) / OLE / ABORTED (внешнее прерывание)
    out: str
    err: str
    cpu: float       # user+sys, секунды
    wall: float
    mem_mb: float | None  # пиковый RSS; None = не удалось замерить (заведомо меньше памяти судьи)
    code: int        # код возврата (отрицательный = сигнал)

_ABORT_SIGNALS = {signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT}

def run(cmd: list[str], inp: str, timeout: float, *, env: dict[str, str] | None = None,
        out_limit: int | None = None) -> Run:
    """Запускает процесс и меряет CPU и память именно этого ребёнка (через wait4)."""
    limit = OUT_LIMIT if out_limit is None else max(1, min(out_limit, OUT_LIMIT))
    with tempfile.TemporaryFile() as fin, tempfile.TemporaryFile() as fout, tempfile.TemporaryFile() as ferr:
        fin.write(inp.encode())
        fin.seek(0)
        t0 = time.perf_counter()
        # A new session prevents Ctrl-C aimed at the agent from becoming a fake RE of a child.
        p = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr, env=CONTEST_ENV if env is None else env,
                             start_new_session=True)
        killed, delay, hwm = "", POLL_START_DELAY, None
        while True:
            pid, status, ru = os.wait4(p.pid, os.WNOHANG)
            if pid:
                break
            if _PROC:
                h = _hwm_mb(p.pid)
                if h is not None:
                    hwm = h if hwm is None else max(hwm, h)
            if not killed:
                if time.perf_counter() - t0 > timeout:
                    killed = "TLE"
                elif os.fstat(fout.fileno()).st_size > limit:
                    killed = "OLE" if out_limit is None else "INPUT_LIMIT"
                if killed:
                    # Kill the whole generator/solution process group, not only its direct parent.
                    try:
                        os.killpg(p.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    except PermissionError:
                        # В ограниченном окружении POSIX-сигнал всей группе может быть запрещён. Не оставляем
                        # дочерний процесс писать дальше: прямой kill хуже для внуков, но безопаснее зависания.
                        try:
                            p.kill()
                        except ProcessLookupError:
                            pass
            time.sleep(delay)
            delay = min(delay * 2, POLL_MAX_DELAY)
        wall = time.perf_counter() - t0
        p.returncode = code = os.waitstatus_to_exitcode(status)
        # Короткий процесс может успеть завершиться между двумя опросами, уже записав слишком большой вывод.
        # Проверяем размер ещё раз, иначе генератор с невалидным мегабайтным входом ошибочно попадёт к validator-у.
        if not killed and os.fstat(fout.fileno()).st_size > limit:
            killed = "OLE" if out_limit is None else "INPUT_LIMIT"
        fout.seek(0)
        ferr.seek(0)
        out = fout.read(limit).decode(errors="replace")
        err = ferr.read()[-2000:].decode(errors="replace")
    if code < 0:
        sig = -code
        if sig == signal.SIGKILL:
            # SIGKILL without our timeout/OLE decision is normally an external abort or an OOM killer,
            # neither of which is evidence of a contestant-program RE.
            st = killed or "ABORTED"
        elif sig in _ABORT_SIGNALS:
            st = "ABORTED"
        else:
            st = "RE"  # SIGSEGV, SIGABRT, SIGFPE, ... are genuine program crashes
    else:
        st = killed or ("RE" if code else "OK")
    return Run(st, out, err, ru.ru_utime + ru.ru_stime, wall, _mem_mb(ru.ru_maxrss, hwm), code)


_BITS_STUB = "\n".join(f"#include <{h}>" for h in """
    algorithm any array atomic bitset cassert cctype cerrno cfloat charconv chrono cinttypes climits clocale
    cmath complex condition_variable csignal cstdarg cstddef cstdint cstdio cstdlib cstring ctime cwchar
    cwctype deque exception forward_list fstream functional future initializer_list iomanip ios iosfwd
    iostream istream iterator limits list locale map memory mutex new numeric optional ostream queue random
    ratio regex set shared_mutex sstream stack stdexcept streambuf string string_view system_error thread
    tuple type_traits typeinfo unordered_map unordered_set utility valarray variant vector""".split()) + "\n"

def _compile(src: Path, out: Path) -> subprocess.CompletedProcess:
    r = subprocess.run([CXX, *CXXFLAGS, "-o", str(out), str(src)], capture_output=True, text=True)
    if r.returncode:
        stub = BUILD / "include" / "bits" / "stdc++.h"
        stub.parent.mkdir(parents=True, exist_ok=True)
        stub.write_text(_BITS_STUB)
        r2 = subprocess.run([CXX, *CXXFLAGS, *CXX_COMPAT, "-I", str(stub.parent.parent), "-include", str(stub),
                             "-o", str(out), str(src)], capture_output=True, text=True)
        if r2.returncode == 0:
            print(f"[judge] {src.name}: собрал только в режиме совместимости с gcc ({CXX})", file=sys.stderr)
            return r2
        r2.stderr = f"{r.stderr}\n--- повтор с заглушкой заголовков ---\n{r2.stderr}"
        return r2
    return r

def command(src: Path) -> list[str]:
    if src.suffix == ".py":
        return [PYTHON, "-B", "-c", _PYTHON_BOOTSTRAP, str(src.resolve())]
    if src.suffix in (".cpp", ".cc", ".cxx"):
        BUILD.mkdir(exist_ok=True)
        digest = hashlib.sha1(src.read_bytes() + " ".join([CXX, *CXXFLAGS]).encode()).hexdigest()[:10]
        exe = (BUILD / f"{src.stem}-{digest}").resolve()  # хэш в имени: старый бинарник не подхватится
        if not exe.exists():
            tmp = exe.with_suffix(f".tmp{os.getpid()}")
            r = _compile(src, tmp)
            if r.returncode:
                raise RuntimeError(f"compile error {src}:\n{r.stderr[-3000:]}")
            os.replace(tmp, exe)  # атомарно, если компилируют несколько процессов
        return [str(exe)]
    raise ValueError(f"не знаю, как запускать {src}")

def last_line(s: str) -> str:
    lines = s.strip().splitlines()
    return lines[-1][-200:] if lines else ""

def same_tokens(out: str, ref: str) -> bool:
    return out.split() == ref.split()


def canonical_test(inp: str) -> str:
    """Тест в каноническом виде: без пробелов в конце строк и без пустых строк в конце, ровно один перевод строки.

    Тест-система проверяет формат строго: 3-4 и 3-5 финала с лишней пустой строкой в конце получили «Некорректный
    тест», а такие же тесты 3-1..3-3 с одним переводом строки были засчитаны."""
    lines = [line.rstrip(" \t\r") for line in inp.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines) + "\n" if lines else ""
