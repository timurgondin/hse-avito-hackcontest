"""Spec-агент: модель пишет validator.py, gen.py (случайные маленькие тесты для стресса) и checker.py,
если ответ неединственный. Агент проверяет их сам.

Самопроверка (без LLM):
  validator  принимает каждый пример из условия и отклоняет пустой тест;
  gen        на 30 seed не падает, даёт не меньше 20 разных тестов, они проходят validator и не роняют эталон;
  checker    принимает вывод эталона и вывод из условия, отклоняет пустой вывод;
  если вывод эталона на примере не совпал с выводом в условии, значит ответов несколько и нужен checker.
При провале модель получает список проблем и чинит (до MAX_REPAIRS раз).
Результат кэшируется: problems/N/validator.py, gen.py, checker.py, spec.json. Повторно не платим токенами.
"""
from __future__ import annotations

import importlib.util
import json
import re
import tempfile
from pathlib import Path

from agent import llm, prompts
from agent.common import examples, source, statement
from agent.judge import PYTHON, TOOL_ENV, command, last_line, run, same_tokens

MAX_REPAIRS = 2
MAX_TOKENS = 6000
GEN_SEEDS = 30


_FENCE = re.compile(r"```([^\n`]*)\n(.*?)```", re.S)
_KEYS = (("validator", "validator"), ("валидатор", "validator"), ("checker", "checker"), ("чекер", "checker"),
         ("generator", "gen"), ("генератор", "gen"), ("gen", "gen"))
_LABEL_LINE = re.compile(r"^\s*(?:#+\s*)?(?:\*\*)?\s*`?(validator|gen|generator|checker)(?:\.py)?`?(?:\*\*)?\s*:?\s*$", re.I)


def _key(s: str) -> str | None:
    s = s.lower()
    for word, key in _KEYS:
        if re.search(rf"(?<![a-zа-я]){word}(?![a-zа-я])", s) or (word == "gen" and "gen.py" in s):
            return key
    return None


def _blocks(text: str) -> list[tuple[str | None, str]]:
    """Блоки кода с меткой. Метку ищем: в строке ```python <метка>, в заголовке перед блоком
    («### validator.py», «**Генератор:**»), в первой строке кода (модель иногда ставит её туда)."""
    found, prev = [], 0
    spans = [(m.start(), m.end(), m.group(1), m.group(2)) for m in _FENCE.finditer(text)]
    if text.count("```") % 2 == 1:  # последний блок не закрыт (ответ обрезан)
        last = text.rfind("```")
        tail = text[last + 3:]
        info, _, code = tail.partition("\n")
        spans.append((last, len(text), info, code))
    for start, end, info, code in spans:
        before = [ln for ln in text[prev:start].splitlines() if ln.strip()]
        prev = end
        label = _key(info.replace("python3", "").replace("python", "").replace("py ", " "))
        if label is None and before:
            label = _key(before[-1])
        lines = code.split("\n")
        first = next((i for i, ln in enumerate(lines) if ln.strip()), None)
        if first is not None and _LABEL_LINE.match(lines[first]):
            label = label or _key(lines[first])
            code = "\n".join(lines[first + 1:])  # голая метка в первой строке кода сломала бы его
        found.append((label, code))
    return found


def parse(text: str) -> tuple[bool | None, str | None, str | None, str | None]:
    m = re.search(r"MULTIPLE_ANSWERS:\s*\**\s*`?(yes|no)", text, re.I)
    multi = None if not m else m.group(1).lower() == "yes"
    got: dict[str, str] = {}
    plain = []
    for label, code in _blocks(text):
        if label and label not in got:
            got[label] = code
        elif not label:
            plain.append(code)
    validator, gen, checker = got.get("validator"), got.get("gen"), got.get("checker")
    if validator is None and plain:          # меток нет совсем: порядок как в промпте
        validator = plain.pop(0)
    if gen is None and plain and "sys.argv" in plain[0]:
        gen = plain.pop(0)
    if checker is None and multi and plain:
        checker = plain.pop(0)
    return multi, validator, gen, checker


def _load_check(code: str):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
    try:
        spec = importlib.util.spec_from_file_location("candidate_checker", f.name)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.check
    finally:
        Path(f.name).unlink(missing_ok=True)


def check_gen(task: Path, gcode: str | None, vcode: str | None, ccode: str | None = None) -> tuple[list[str], list[str]]:
    """(проблемы генератора, проблемы checker'а на тестах генератора)."""
    if gcode is None:
        return ["нет блока ```python gen"], []
    gp: list[str] = []
    cp: list[str] = []
    check = None
    if ccode:
        try:
            check = _load_check(ccode)
        except Exception:  # noqa: BLE001  проблему загрузки сообщит selfcheck
            check = None
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as g, \
            tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as v:
        g.write(gcode)
        v.write(vcode or "")
    try:
        ref_cmd = command(source(task, "correct"))
        outs = set()
        for seed in range(1, GEN_SEEDS + 1):
            r = run([PYTHON, g.name, str(seed)], "", 10, env=TOOL_ENV)
            if r.status != "OK" or not r.out.strip():
                gp.append(f"генератор на seed {seed}: {r.status}, {last_line(r.err) or 'пустой вывод'}")
                break
            outs.add(r.out)
            if vcode:
                vr = run([PYTHON, v.name], r.out, 10, env=TOOL_ENV)
                if vr.status != "OK":
                    gp.append(f"генератор на seed {seed} выдал тест, который не прошёл валидатор "
                              f"({last_line(vr.err or vr.out)}):\n```\n{r.out[:600]}```")
                    break
            ref = run(ref_cmd, r.out, 10)
            if ref.status != "OK":
                gp.append(f"правильное решение падает на тесте генератора (seed {seed}): {last_line(ref.err)}. "
                          f"Значит тест нарушает условие, а валидатор это пропустил: почини оба.\n```\n{r.out[:600]}```")
                break
            if check is not None and not cp:
                try:
                    ok = bool(check(r.out, ref.out, ref.out))
                except Exception as e:  # noqa: BLE001
                    ok = False
                    ref_err = f" (исключение {type(e).__name__}: {e})"
                else:
                    ref_err = ""
                if not ok:
                    cp.append(f"checker отверг вывод правильного решения на тесте генератора (seed {seed}){ref_err}. "
                              f"Тест:\n```\n{r.out[:600]}```\nВывод правильного решения:\n```\n{ref.out[:600]}```")
        if not gp and len(outs) < GEN_SEEDS * 2 // 3:
            gp.append(f"генератор почти не меняется: {len(outs)} разных тестов на {GEN_SEEDS} seed. Генерируй параметры "
                      f"случайно, а не выбирай тест из фиксированного списка")
    finally:
        Path(g.name).unlink(missing_ok=True)
        Path(v.name).unlink(missing_ok=True)
    return gp, cp


def selfcheck(task: Path, multi: bool | None, vcode: str | None, ccode: str | None) -> tuple[list[str], list[str]]:
    """(проблемы валидатора, проблемы checker'а)."""
    vp, cp = [], []
    exs = examples(statement(task))

    if vcode is None:
        vp.append("нет блока ```python validator")
    else:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(vcode)
        try:
            for i, (inp, _) in enumerate(exs, 1):
                r = run([PYTHON, f.name], inp, 10, env=TOOL_ENV)
                if r.status != "OK":
                    why = "таймаут" if r.status == "TLE" else last_line(r.err or r.out) or f"код {r.code}"
                    vp.append(f"Валидатор отклонил пример {i} из условия, хотя он заведомо корректен:\n```\n{inp[:1500]}```\n"
                              f"Причина: {why}")
            r = run([PYTHON, f.name], "", 10, env=TOOL_ENV)
            if r.status == "OK":
                vp.append("Валидатор принял пустой тест, значит он почти ничего не проверяет")
        finally:
            Path(f.name).unlink(missing_ok=True)

    if not exs:
        return vp, cp
    ref_cmd = command(source(task, "correct"))
    refs = [run(ref_cmd, inp, 10).out for inp, _ in exs]

    if ccode is None:
        if multi:
            cp.append("MULTIPLE_ANSWERS: yes, но нет блока ```python checker")
        diff = [i for i, ((_, out), ref) in enumerate(zip(exs, refs), 1) if not same_tokens(out, ref)]
        if diff:
            cp.append(f"Вывод правильного решения на примере {diff[0]} отличается от вывода в условии, значит верных "
                      f"ответов несколько (или нужна погрешность): напиши checker и поставь MULTIPLE_ANSWERS: yes")
        return vp, cp

    try:
        check = _load_check(ccode)
    except Exception as e:  # noqa: BLE001
        return vp, cp + [f"checker не загружается: {type(e).__name__}: {e}"]
    for i, ((inp, out), ref) in enumerate(zip(exs, refs), 1):
        for name, cand, want in (("вывод правильного решения", ref, True),
                                 ("вывод из условия", out, True),
                                 ("пустой вывод", "", False)):
            try:
                got = bool(check(inp, cand, ref))
            except Exception as e:  # noqa: BLE001
                got = False if not want else f"исключение {type(e).__name__}: {e}"
            if got is not want:
                cp.append(f"checker на примере {i}: {name} дал {got}, а должен {want}")
    return vp, cp


def build(task: Path, force: bool = False, log=print) -> dict:
    """Готовит validator/checker для задачи. Возвращает {"multi", "validator", "checker", "tokens", "cached"}."""
    meta_path = task / "spec.json"
    if meta_path.exists() and not force:
        return {**json.loads(meta_path.read_text()), "tokens": 0, "cached": True}
    meta_path.unlink(missing_ok=True)  # если прогон оборвётся (квота), следующий начнёт spec заново, а не возьмёт старый кэш

    msgs = [{"role": "user", "content": prompts.SPEC.format(statement=statement(task))}]
    tokens, multi, vcode, gcode, ccode = 0, None, None, None, None
    vp, gp, cp = ["не запускали"], [], []
    for attempt in range(1 + MAX_REPAIRS):
        text, usage = llm.ask(msgs, max_tokens=MAX_TOKENS, tag=f"spec {task.name} #{attempt}")
        tokens += usage.get("total_tokens", 0)
        m, v, g, c = parse(text)
        multi = m if m is not None else multi
        # при починке модель может прислать только исправленные блоки
        vcode, gcode, ccode = v or vcode, g or gcode, c or ccode
        vp, cp = selfcheck(task, multi, vcode, ccode)
        gp, cp_gen = check_gen(task, gcode, vcode if not vp else None, ccode if not cp else None)
        cp += cp_gen
        ok = lambda probs: "ok" if not probs else "FAIL"  # noqa: E731
        log(f"[{task.name}] spec #{attempt}: multi={multi} validator={ok(vp)} gen={ok(gp)} "
            f"checker={'нет' if ccode is None and not cp else ok(cp)} ({usage.get('total_tokens', 0)} ток.)")
        if not vp and not gp and not cp:
            break
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": prompts.SPEC_REPAIR.format(
                     problems="\n".join(f"- {p}" for p in vp + gp + cp))}]

    for name in ("validator.py", "gen.py", "checker.py"):
        (task / name).unlink(missing_ok=True)
    has_v = vcode is not None and not vp
    has_g = gcode is not None and not gp
    has_c = ccode is not None and not cp
    if has_v:
        (task / "validator.py").write_text(vcode, encoding="utf-8")
    if has_g:
        (task / "gen.py").write_text(gcode, encoding="utf-8")
    if has_c:
        (task / "checker.py").write_text(ccode, encoding="utf-8")
    need_checker = bool(multi) or any("отличается" in p for p in cp)
    meta = {"multi": need_checker, "validator": has_v, "gen": has_g, "checker": has_c,
            "problems": vp + gp + cp}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if vp:
        log(f"[{task.name}] ВНИМАНИЕ: валидатор не прошёл самопроверку, тесты не будут проверяться на ограничения")
    if gp:
        log(f"[{task.name}] ВНИМАНИЕ: генератора для стресса нет, стресс-фаза пропускается")
    if need_checker and not has_c:
        log(f"[{task.name}] ВНИМАНИЕ: ответ неединственный, а checker'а нет: WA засчитывать не будем, только RE/TLE")
    return {**meta, "tokens": tokens, "cached": False}
