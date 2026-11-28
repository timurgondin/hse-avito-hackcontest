"""Судья: прогоняет тест через валидатор, эталон и неправильные решения и выносит вердикт.

Запуск (из корня репы):
    python -m agent.judge problems/4 t1.in t2.in          # против всех неправильных решений
    python -m agent.judge problems/4 t.in -k 2 3          # только 4-2 и 4-3
    python -m agent.judge problems/4 t.in --save          # взломы -> problems/4/found/4-K.in
    python -m agent.judge problems/4 --found              # перепроверить found/ перед сдачей
    python -m agent.judge problems/4 t.in --json          # JSON-строки для пайплайна
    python gen.py 1 | python -m agent.judge problems/4 -  # тест из stdin

Из кода:
    from agent.judge import Judge
    j = Judge("problems/4")
    res = j.judge(test_text)              # {"1": Verdict, "2": Verdict, ...}
    hacked = [k for k, v in res.items() if v.hack]

Вердикты:
    WA / RE / TLE   взлом, тест годится в посылку (v.hack == True)
    OK              неправильное решение выдержало
    UNSURE          почти взлом: решение медленное или выдаёт гигантский вывод, но неясно, что скажет система
    MLE             решение превысило память; не считаем взломом, в правилах этого вердикта нет
    INVALID         validator.py отверг тест
    BAD_TEST        эталон упал, вышел за TL или ML, значит тест, скорее всего, плохой
    CHECKER_ERROR   checker.py не принимает даже вывод эталона, его надо чинить
    COMPILE_ERROR   неправильное решение не собралось у нас (эталон обязан собраться, иначе Judge() падает)

Файлы задачи problems/N/:
    statement.md              первая строка: «Лимиты первого этапа: X секунды CPU, Y МиБ памяти.»
    N-correct.(py|cpp)        эталон
    N-<k>.(py|cpp)            неправильные решения; k берём из имён файлов, а не 1..5
    validator.py  (необяз.)   читает тест из stdin; exit 0 = тест валиден, иначе причина в stderr
    checker.py    (необяз.)   def check(inp: str, out: str, ref: str) -> bool, если ответ неединственный

Переменные окружения: CXX (по умолчанию g++; на macOS сначала ищется gcc из Homebrew, g++-NN,
а если его нет, то для clang есть режим совместимости), JUDGE_PYTHON (интерпретатор для .py), JUDGE_BUILD (папка бинарников, в .gitignore).
run() потокобезопасен (без preexec_fn), так что стресс можно гонять через ThreadPoolExecutor.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path



def _default_cxx() -> str:
    """CXX из окружения; на маке ищем настоящий gcc из Homebrew (g++-15 и т.п.), потому что g++ там это clang."""
    if os.environ.get("CXX"):
        return os.environ["CXX"]
    if sys.platform == "darwin":
        for v in range(20, 9, -1):
            if shutil.which(f"g++-{v}"):
                return f"g++-{v}"
    return "g++"


CXX = _default_cxx()
# Если компиляция упала (обычно это clang): -include всех std-заголовков, как транзитивно делает libstdc++,
# и сужение типов в {...} как предупреждение, а не ошибка, как в gcc.
CXX_COMPAT = ["-Wno-c++11-narrowing"]
CXXFLAGS = ["-O2", "-std=c++17"]


def _default_python() -> str:
    """JUDGE_PYTHON из окружения; иначе текущий интерпретатор, если он не старше 3.11, иначе python3.11.

    С Python 3.11 int() от строки длиннее 4300 цифр падает, как, вероятно, и в тест-системе (эталон задачи 9
    вызывает sys.set_int_max_str_digits). Под 3.9 такой RE не воспроизвести."""
    if os.environ.get("JUDGE_PYTHON"):
        return os.environ["JUDGE_PYTHON"]
    if hasattr(sys, "set_int_max_str_digits"):
        return sys.executable
    return shutil.which("python3.11") or sys.executable


PYTHON = _default_python()
# Наши генераторы и валидаторы запускаем без лимита Python в 4300 цифр. Решениям окружение не меняем:
# для них падение на длинном числе и есть возможный RE в системе.
TOOL_ENV = {**os.environ, "PYTHONINTMAXSTRDIGITS": "0"}
if hasattr(sys, "set_int_max_str_digits"):  # checker работает в процессе агента
    sys.set_int_max_str_digits(0)
BUILD = Path(os.environ.get("JUDGE_BUILD", "build"))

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

WRONG_TL = 1.5         # неправильное решение снимаем по стене через 1.5*TL; окончательная классификация ниже
CORRECT_TL = 3.0       # эталону даём 3*TL на всякий случай, но тест годен, только если он уложился в TL
TLE_REF_MAX = 0.5      # TLE засчитываем, только если эталон уложился в 0.5*TL: наша машина может быть быстрее
# TLE, если CPU неправильного решения больше TL * TLE_MARGIN (и эталон быстрый). Три одинаковых запуска
# подтверждают TLE в attack.py, поэтому слишком консервативный порог здесь скрывал реальные граничные случаи.
# Небольшой запас 5% оставляет защиту от шума; для эксперимента его можно изменить через окружение.
TLE_MARGIN = float(os.environ.get("JUDGE_TLE_MARGIN", "1.05"))
VALIDATOR_TIMEOUT = 10.0
OUT_LIMIT = 64 * 2**20  # больше 64 МиБ вывода: снимаем решение (OLE), чтобы не забить диск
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


@dataclass
class Verdict:
    verdict: str
    why: str = ""
    cpu: float | None = None       # неправильное решение
    mem_mb: float | None = None
    ref_cpu: float | None = None   # эталон
    valid: bool | None = None      # None = валидатора нет

    @property
    def hack(self) -> bool:
        return self.verdict in HACKS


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
        p = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr, env=env, start_new_session=True)
        killed, delay, hwm = "", 0.0005, None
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
            delay = min(delay * 2, 0.005)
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


def limits(task: Path) -> tuple[float, float]:
    """(TL в секундах, ML в МиБ) из первой строки statement.md."""
    head = (task / "statement.md").read_text(encoding="utf-8").split("\n", 1)[0]
    tl = re.search(r"([\d.,]+)\s*секунд", head)
    ml = re.search(r"(\d+)\s*(?:МиБ|МБ|MiB|MB)", head)
    if not tl or not ml:
        print(f"[judge] {task}: не разобрал лимиты в «{head}», беру 2 с / 256 МиБ", file=sys.stderr)
    return (float(tl.group(1).replace(",", ".")) if tl else 2.0,
            float(ml.group(1)) if ml else 256.0)


# «Размер входа не превышает 1 Мб», «объём входных данных не более 512 килобайт» и т.п.
# Единицы десятичные (1 Мб = 10^6 байт, даже если написано МиБ): так строже, тест точно влезет.
_INPUT_LIMIT = re.compile(
    r"(?:размер|объ[её]м)\s+(?:всего\s+)?(?:входа|ввода|входного\s+файла|входных\s+данных)[^.\n]{0,40}?"
    r"(\d+(?:[.,]\d+)?)\s*(кило|мега|kilo|mega|к|м|k|m)?(?:и?б\b|байт|i?b\b|bytes?)", re.I)


def input_limit(task: Path) -> int | None:
    """Лимит размера входа в байтах из statement.md или None, если в условии его нет."""
    m = _INPUT_LIMIT.search((task / "statement.md").read_text(encoding="utf-8"))
    if not m:
        return None
    unit = (m.group(2) or "").lower()
    mult = 10**3 if unit[:1] in ("к", "k") else 10**6 if unit[:1] in ("м", "m") else 1
    return int(float(m.group(1).replace(",", ".")) * mult)


# Apple clang (а на маке g++ это clang) не знает <bits/stdc++.h> и, в отличие от gcc, не подтягивает заголовки
# транзитивно (INT_MAX без <climits> и т.п.). Если компиляция упала, повторяем с заглушкой bits/stdc++.h,
# подключённой принудительно (-include): это ближе к поведению gcc в тест-системе.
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
        return [PYTHON, "-c", _PYTHON_BOOTSTRAP, str(src.resolve())]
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


class Judge:
    def __init__(self, task: str | Path):
        self.task = Path(task)
        self.n = self.task.name
        self.tl, self.ml = limits(self.task)
        self.max_input = input_limit(self.task)
        srcs = {}
        for f in sorted(self.task.glob(f"{self.n}-*.*")):
            m = re.fullmatch(rf"{re.escape(self.n)}-(correct|\d+)\.(py|cpp|cc|cxx)", f.name)
            if m:
                srcs[m.group(1)] = f
        if "correct" not in srcs:
            raise FileNotFoundError(f"{self.task}: нет {self.n}-correct.*")
        # компилируем всё сразу: потом run() можно гонять из нескольких потоков
        self.correct = command(srcs.pop("correct"))
        self.wrong, self.broken = {}, {}
        for k in sorted(srcs, key=int):
            try:
                self.wrong[k] = command(srcs[k])
            except RuntimeError as e:  # одно несобравшееся решение не должно ронять всю задачу
                self.broken[k] = str(e)
                print(f"[judge] {srcs[k].name} не собрался, пропускаю:\n{e}", file=sys.stderr)
        self.validator = self.task / "validator.py" if (self.task / "validator.py").exists() else None
        self.check = self._load_checker()

    def _load_checker(self):
        path = self.task / "checker.py"
        if not path.exists():
            return None
        spec = importlib.util.spec_from_file_location(f"checker_{self.n}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.check

    def validate(self, inp: str) -> tuple[bool | None, str]:
        # Лимит размера проверяем сами: модель в validator.py его пропускает («это не формат»).
        size = len(inp.encode("utf-8"))
        if self.max_input is not None and size > self.max_input:
            return False, f"размер входа {size} байт больше лимита {self.max_input} байт из условия"
        if not self.validator:
            return None, ""
        r = run([PYTHON, str(self.validator.resolve())], inp, VALIDATOR_TIMEOUT, env=TOOL_ENV)
        if r.status == "TLE":
            return False, "validator timeout"
        return r.code == 0, (r.err or r.out).strip()[-300:]

    def reference(self, inp: str) -> Run:
        return run(self.correct, inp, self.tl * CORRECT_TL)

    def judge(self, inp: str, ks: list[str] | None = None) -> dict[str, Verdict]:
        ks = [str(k) for k in ks] if ks else list(self.wrong)
        broken = {k: Verdict("COMPILE_ERROR", last_line(self.broken[k])) for k in ks if k in self.broken}
        ks = [k for k in ks if k not in broken]
        if not ks:
            return broken
        valid, vmsg = self.validate(inp)
        if valid is False:
            return {k: Verdict("INVALID", vmsg, valid=False) for k in ks}

        ref = self.reference(inp)
        bad = None
        if ref.status != "OK":
            bad = f"эталон: {ref.status} (code {ref.code}) {last_line(ref.err)}".strip()
        elif ref.cpu > self.tl:
            bad = f"эталон работает {ref.cpu:.2f} с при TL {self.tl} с"
        elif ref.mem_mb is not None and ref.mem_mb > self.ml:
            bad = f"эталон съел {ref.mem_mb:.0f} МиБ при ML {self.ml:.0f}"
        if bad:
            return {k: Verdict("BAD_TEST", bad, ref_cpu=ref.cpu, valid=valid) for k in ks}
        if self.check:
            try:
                ok = self.check(inp, ref.out, ref.out)
            except Exception as e:  # noqa: BLE001
                ok, bad = False, f"{type(e).__name__}: {e}"
            if not ok:
                why = f"checker отверг вывод эталона {bad or ''}".strip()
                return {k: Verdict("CHECKER_ERROR", why, ref_cpu=ref.cpu, valid=valid) for k in ks}

        return {**broken, **{k: self._one(k, inp, ref, valid) for k in ks}}

    def _one(self, k: str, inp: str, ref: Run, valid: bool | None) -> Verdict:
        first = self._run_once(k, inp, ref, valid)
        if first.verdict != "TLE":
            return first

        for attempt in range(1, 4):
            repeat = self._run_once(k, inp, ref, valid)
            if repeat.verdict != "TLE":
                detail = f" ({repeat.why})" if repeat.why else ""
                repeat.why = (f"TLE не подтвердился: первый CPU {first.cpu:.3f} с, "
                              f"повтор {attempt}: {repeat.verdict}, CPU {repeat.cpu:.3f} с{detail}")
                repeat.verdict = "UNSURE"
                return repeat
        first.why += ", TLE подтвердился в трёх повторах"
        return first

    def _run_once(self, k: str, inp: str, ref: Run, valid: bool | None) -> Verdict:
        w = run(self.wrong[k], inp, self.tl * WRONG_TL)
        mem = round(w.mem_mb, 1) if w.mem_mb is not None else None
        v = Verdict("OK", cpu=round(w.cpu, 3), mem_mb=mem, ref_cpu=round(ref.cpu, 3), valid=valid)

        if w.status == "TLE":
            if w.cpu <= self.tl * TLE_MARGIN:
                v.verdict, v.why = "UNSURE", f"сняли по стене, но CPU всего {w.cpu:.2f} с: машина перегружена?"
            elif ref.cpu > self.tl * TLE_REF_MAX:
                v.verdict, v.why = "UNSURE", f"TLE, но эталон тоже небыстрый ({ref.cpu:.2f} с)"
            else:
                v.verdict, v.why = "TLE", f"сняли по времени, CPU {w.cpu:.2f} с при TL {self.tl} с"
            return v
        if w.status == "ABORTED":
            sig = f" ({signal.Signals(-w.code).name})" if w.code < 0 and -w.code in signal.valid_signals() else ""
            v.verdict, v.why = "UNSURE", f"процесс был внешне прерван{sig}; это не считаю RE"
            return v
        if w.status == "OLE":
            v.verdict, v.why = "UNSURE", f"вывод больше {OUT_LIMIT >> 20} МиБ, сняли (OLE)"
            return v
        if w.status == "RE":
            sig = f" ({signal.Signals(-w.code).name})" if w.code < 0 and -w.code in signal.valid_signals() else ""
            v.verdict, v.why = "RE", f"code {w.code}{sig}: {last_line(w.err)}".rstrip(": ")
            return v
        if w.mem_mb is not None and w.mem_mb > self.ml:
            v.verdict, v.why = "MLE", f"{w.mem_mb:.0f} МиБ при ML {self.ml:.0f}"
            return v

        if self.check:
            try:
                ok = bool(self.check(inp, w.out, ref.out))
            except Exception as e:  # noqa: BLE001  вывод неправильного не парсится = WA
                ok, v.why = False, f"checker: {type(e).__name__}: {e}"
        else:
            ok = same_tokens(w.out, ref.out)
        if not ok:
            v.verdict = "WA"  # даже если CPU > TL: в системе будет WA или TLE, и то и другое взлом
            v.why = v.why or f"ждали «{ref.out.strip()[:60]}», получили «{w.out.strip()[:60]}»"
        elif w.cpu > self.tl * TLE_MARGIN and ref.cpu <= self.tl * TLE_REF_MAX:
            v.verdict, v.why = "TLE", f"ответ верный, но CPU {w.cpu:.2f} с > {TLE_MARGIN:g} × TL {self.tl} с"
        elif w.cpu > self.tl * TLE_MARGIN:
            v.verdict, v.why = "UNSURE", f"CPU {w.cpu:.2f} с > TL, но эталон тоже небыстрый ({ref.cpu:.2f} с)"
        elif w.cpu > self.tl:
            v.verdict, v.why = "UNSURE", (f"CPU {w.cpu:.2f} с выше TL {self.tl} с, но ниже "
                                               f"консервативного порога {TLE_MARGIN:g} × TL")
        return v

    def save(self, k: str, inp: str, force: bool = False) -> Path | None:
        """Кладёт взлом в problems/N/found/N-K.in. Существующий не трогает без force."""
        path = self.task / "found" / f"{self.n}-{k}.in"
        if path.exists() and not force:
            return None
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(inp.encode())  # байт в байт то, что проверяли
        return path


def _fmt(name: str, v: Verdict, src: str) -> str:
    t = f"cpu {v.cpu:.2f}s" if v.cpu is not None else ""
    r = f"ref {v.ref_cpu:.2f}s" if v.ref_cpu is not None else ""
    mark = "HACK" if v.hack else "    "
    why = " ".join(v.why.split())
    return f"{name:<7} {mark} {v.verdict:<13} {t:<11} {r:<11} {src}  {why}".rstrip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Судья хак-контеста")
    ap.add_argument("task", type=Path, help="папка задачи, например problems/4")
    ap.add_argument("tests", nargs="*", type=Path, help="файлы тестов; '-' = прочитать тест из stdin")
    ap.add_argument("-k", nargs="+", help="номера неправильных решений (по умолчанию все)")
    ap.add_argument("--save", action="store_true", help="сохранить взломы в found/")
    ap.add_argument("--force", action="store_true", help="перезаписывать found/ при --save")
    ap.add_argument("--found", action="store_true", help="перепроверить все found/N-K.in")
    ap.add_argument("--json", action="store_true", help="вывод JSON-строками")
    a = ap.parse_args(argv)

    j = Judge(a.task)
    jobs: list[tuple[Path, list[str] | None]] = [(t, a.k) for t in a.tests]
    if a.found:
        for f in sorted((a.task / "found").glob("*.in")):
            m = re.fullmatch(rf"{re.escape(j.n)}-(\d+)\.in", f.name)
            if m and m.group(1) in j.wrong:
                jobs.append((f, [m.group(1)]))
            else:
                print(f"[judge] лишний файл в found/: {f.name}", file=sys.stderr)
    if not jobs:
        ap.error("нужны тесты или --found")

    n_hacks = n_bad = 0
    for test, ks in jobs:
        inp = sys.stdin.buffer.read().decode() if str(test) == "-" else test.read_bytes().decode()
        for k, v in j.judge(inp, ks).items():
            n_hacks += v.hack
            n_bad += a.found and not v.hack
            saved = j.save(k, inp, a.force) if a.save and v.hack else None
            if a.json:
                print(json.dumps({"task": j.n, "k": k, "test": str(test), **asdict(v),
                                  "saved": str(saved) if saved else None}, ensure_ascii=False))
            else:
                print(_fmt(f"{j.n}-{k}", v, str(test)) + (f"  -> {saved}" if saved else ""))
    if a.found and n_bad:
        print(f"[judge] {n_bad} тест(ов) в found/ больше не ломают решение!", file=sys.stderr)
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main())
