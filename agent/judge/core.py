"""Валидность входа, сравнение ответов и вердикты для решений одной задачи."""
from __future__ import annotations

import ast
import importlib.util
import json
import re
import signal
import sys
from dataclasses import dataclass
from pathlib import Path

from agent.config import (CHECKER_FAILURES_KEPT, CHECKER_FILE, CORRECT_TL, JUDGE_TLE_REPEATS, OUT_LIMIT, SPEC_FILE,
                          TLE_REF_MAX, VALIDATOR_FILE, VALIDATOR_TIMEOUT, WRONG_TL)
from agent.problem import found_test, input_limit, limits, readable_artifact, solution_files
from .sandbox import HACKS, PYTHON, TLE_MARGIN, TOOL_ENV, Run, command, last_line, run, same_tokens


LAYOUTS = (0, 1, 2)  # раскладка вывода для checker'а: как есть / токен в строке / все токены в одной строке


def reflow(text: str, layout: int) -> str:
    if layout == 0:
        return text
    tokens = text.split()
    return ("\n" if layout == 1 else " ").join(tokens) + "\n"


# Причина отказа валидатора, которая говорит о размере всего входа, а не о величине из условия.
_SIZE_REASON = re.compile(r"input[ _-]?(?:size|too|is too|exceed)|size[ _-]?(?:exceed|limit)|too (?:large|long|big)|"
                          r"\b(?:\d+\s*)?(?:MB|Mb|KB|МБ|Мб|КБ)\b|bytes?\b|байт|мегабайт|размер входа|размер ввода",
                          re.I)
SIZE_REJECT_MIN_BYTES = 200_000
NOSIZE_VALIDATOR = "validator.nosize.py"  # копия без выдуманного лимита размера входа


def validate_input(inp: str, max_input: int | None, validator: Path | None) -> tuple[bool | None, str]:
    """(годен ли вход, почему). None — валидатора нет. Решения не нужны, поэтому этим пользуется и pack."""
    # Лимит размера проверяем сами: модель в validator.py его пропускает («это не формат»).
    size = len(inp.encode("utf-8"))
    if max_input is not None and size > max_input:
        return False, f"размер входа {size} байт больше лимита {max_input} байт из условия"
    if not validator:
        return None, ""
    r = run([PYTHON, str(validator.resolve())], inp, VALIDATOR_TIMEOUT, env=TOOL_ENV)
    why = (r.err or r.out).strip()[-300:]
    if r.code != 0 and max_input is None and size > SIZE_REJECT_MIN_BYTES and _SIZE_REASON.search(why):
        # Валидатор от модели выдумал лимит размера входа («1 MB»), которого в условии нет: на финале так стали
        # INVALID все максимальные тесты задач 1, 3, 4. Лимит из условия проверен выше; остальное не проверено.
        return None, f"validator ограничил размер входа, а в условии лимита нет ({why[:80]}): вход не проверен"
    if r.status == "TLE":
        # Валидаторы от модели часто проверяют гарантии попарно, за O(N^2): на максимальном входе они не успевают,
        # и без этого все TLE-тесты задачи стали бы INVALID. Такой вход считаем непроверенным, как без валидатора;
        # эталон всё равно обязан уложиться в лимиты (BAD_TEST), а взлом помечается valid=None.
        return None, f"validator не успел за {VALIDATOR_TIMEOUT:g} с: вход не проверен"
    return r.code == 0, why


def _stdin_names(tree: ast.AST) -> set[str]:
    """Имена переменных, которым присвоен весь stdin: data = sys.stdin.read() и т.п."""
    names: set[str] = set()
    for _ in range(3):  # encoded = data.encode() тоже весь вход
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                src = ast.unparse(node.value.func)
                if (src.endswith(("stdin.read", "stdin.buffer.read")) or src == "open(0).read"
                        or (src.endswith(".encode") and src[:-len(".encode")] in names)):
                    names.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return names


def _big_number(node: ast.AST) -> bool:
    """В выражении есть число от 10^4 (1_000_000, 1024 * 1024, 10**6) или именованная константа."""
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and sub.id.isupper():
            return True
        if isinstance(sub, (ast.Constant, ast.BinOp)):
            try:
                value = eval(compile(ast.Expression(sub), "<size>", "eval"), {"__builtins__": {}})  # noqa: S307
            except Exception:  # noqa: BLE001
                continue
            if isinstance(value, (int, float)) and value >= 10**4:
                return True
    return False


def strip_size_checks(code: str) -> str | None:
    """Убирает из валидатора проверку размера всего входа (if/assert с len(data) и большим числом).

    None — таких проверок нет или код не разбирается. Нужен, когда в условии лимита размера нет, а модель его
    выдумала: тогда остальные проверки валидатора на максимальном тесте всё ещё работают."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    names = _stdin_names(tree)
    if not names:
        return None

    def size_test(test: ast.AST) -> bool:
        for call in ast.walk(test):
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "len"
                    and call.args):
                continue
            arg = call.args[0]
            if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute) and arg.func.attr == "encode":
                arg = arg.func.value
            if isinstance(arg, ast.Name) and arg.id in names and _big_number(test):
                return True
        return False

    changed = False
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and size_test(node.test):
            node.test, changed = ast.Constant(False), True
        elif isinstance(node, ast.Assert) and size_test(node.test):
            node.test, changed = ast.Constant(True), True
    return ast.unparse(tree) + "\n" if changed else None


def task_validator(task: Path) -> Path | None:
    validator = readable_artifact(task, VALIDATOR_FILE)
    if not validator.exists():
        return None
    if input_limit(task) is None:
        stripped = strip_size_checks(validator.read_text(encoding="utf-8"))
        if stripped:
            copy = validator.with_name(NOSIZE_VALIDATOR)
            if not copy.exists() or copy.read_text(encoding="utf-8") != stripped:
                copy.write_text(stripped, encoding="utf-8")
            return copy
    return validator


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

class Judge:
    def __init__(self, task: str | Path):
        self.task = Path(task)
        self.n = self.task.name
        self.tl, self.ml = limits(self.task)
        self.max_input = input_limit(self.task)
        srcs = solution_files(self.task)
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
        self.validator = task_validator(self.task)
        self.check = self._load_checker()
        # Тесты, на которых checker отверг вывод эталона: по ним оркестратор чинит checker (самые маленькие).
        self.checker_failures: list[tuple[str, str]] = []
        self.checker_rev = self._checker_rev()

    def _checker_rev(self) -> int:
        """Номер версии checker'а из spec.json: память раундов не должна винить исправленный checker."""
        meta = readable_artifact(self.task, SPEC_FILE)
        try:
            return int(json.loads(meta.read_text()).get("checker_rev", 0)) if meta.exists() else 0
        except (ValueError, OSError):
            return 0

    def reload_checker(self) -> None:
        self.check = self._load_checker()
        self.checker_failures = []
        self.checker_rev = self._checker_rev()

    def _note_checker_failure(self, inp: str, ref_out: str) -> None:
        fails = self.checker_failures
        if any(x == inp for x, _ in fails):
            return
        if len(fails) < CHECKER_FAILURES_KEPT:
            fails.append((inp, ref_out))
        else:
            worst = max(range(len(fails)), key=lambda i: len(fails[i][0]))
            if len(inp) < len(fails[worst][0]):
                fails[worst] = (inp, ref_out)

    def _load_checker(self):
        path = readable_artifact(self.task, CHECKER_FILE)
        if not path.exists():
            return None
        spec = importlib.util.spec_from_file_location(f"checker_{self.n}_{path.stat().st_mtime_ns}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.check

    def validate(self, inp: str) -> tuple[bool | None, str]:
        return validate_input(inp, self.max_input, self.validator)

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
        layout = 0
        if self.check:
            ok, bad = self._checks(inp, ref.out, ref.out, 0)
            if not ok:
                # checker от модели часто разбирает вывод по строкам, а эталон печатает список в одну строку (задача
                # 4 финала). Настоящий checker читает токены, поэтому пробуем тот же ответ в другой раскладке.
                layout = next((h for h in LAYOUTS[1:] if self._checks(inp, ref.out, ref.out, h)[0]), None)
            if layout is None:
                self._note_checker_failure(inp, ref.out)
                why = f"checker отверг вывод эталона {bad or ''}".strip()
                return {k: Verdict("CHECKER_ERROR", why, ref_cpu=ref.cpu, valid=valid) for k in ks}

        return {**broken, **{k: self._one(k, inp, ref, valid, layout) for k in ks}}

    def _checks(self, inp: str, out: str, ref: str, layout: int) -> tuple[bool, str]:
        """(принял ли checker out, текст исключения) после перекладки out и ref в раскладку layout."""
        try:
            return bool(self.check(inp, reflow(out, layout), reflow(ref, layout))), ""
        except Exception as e:  # noqa: BLE001
            return False, f"{type(e).__name__}: {e}"

    def _accepted(self, inp: str, out: str, ref: str, layout: int) -> tuple[bool, str]:
        """WA только если вывод отвергнут во всех раскладках, в которых checker принимает эталон."""
        ok, err = self._checks(inp, out, ref, layout)
        if ok:
            return True, ""
        for h in LAYOUTS:
            if h != layout and self._checks(inp, ref, ref, h)[0] and self._checks(inp, out, ref, h)[0]:
                return True, ""
        return False, err

    def _one(self, k: str, inp: str, ref: Run, valid: bool | None, layout: int = 0) -> Verdict:
        first = self._run_once(k, inp, ref, valid, layout)
        if first.verdict == "RE" and "EOFError" in first.why:
            # Python-решение упало, дочитывая строку, которой во входе нет (например, N = 0 без пустой второй строки).
            # Тест-система так не падает: на финале «0\n» против 1-2..1-5 получил «Неудачный взлом». Засчитываем RE,
            # только если решение падает и тогда, когда в конце входа есть пустая строка.
            padded = self._run_once(k, inp + "\n", ref, valid, layout)
            if padded.verdict != "RE":
                padded.verdict = "UNSURE"
                padded.why = ("RE только из-за отсутствия пустой строки в конце входа (EOFError); "
                              "с пустой строкой решение не падает")
                return padded
        if first.verdict != "TLE":
            return first

        for attempt in range(1, JUDGE_TLE_REPEATS + 1):
            repeat = self._run_once(k, inp, ref, valid, layout)
            if repeat.verdict != "TLE":
                detail = f" ({repeat.why})" if repeat.why else ""
                repeat.why = (f"TLE не подтвердился: первый CPU {first.cpu:.3f} с, "
                              f"повтор {attempt}: {repeat.verdict}, CPU {repeat.cpu:.3f} с{detail}")
                repeat.verdict = "UNSURE"
                return repeat
        first.why += ", TLE подтвердился в трёх повторах"
        return first

    def _run_once(self, k: str, inp: str, ref: Run, valid: bool | None, layout: int = 0) -> Verdict:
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
            ok, err = self._accepted(inp, w.out, ref.out, layout)
            if err:  # вывод неправильного не парсится = WA
                v.why = f"checker: {err}"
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
        path = found_test(self.task, k)
        if path.exists() and not force:
            return None
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(inp.encode())  # байт в байт то, что проверяли
        return path
