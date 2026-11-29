"""Самопроверка валидатора, генератора и чекера на эталонном решении."""
from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path

from agent.config import SPEC_CHECK_TIMEOUT, SPEC_GEN_MAX_BAD, SPEC_GEN_SEEDS, SPEC_MIN_UNIQUE
from agent.judge import PYTHON, TOOL_ENV, command, last_line, run, same_tokens
from agent.problem import examples, source, statement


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

def check_gen(task: Path, gcode: str | None, vcode: str | None,
              ccode: str | None = None) -> tuple[list[str], list[str]]:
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
        bad: list[str] = []  # проблемы отдельных seed; до SPEC_GEN_MAX_BAD штук генератор всё равно годен
        for seed in range(1, SPEC_GEN_SEEDS + 1):
            if len(bad) > SPEC_GEN_MAX_BAD:
                break
            r = run([PYTHON, g.name, str(seed)], "", SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
            if r.status != "OK" or not r.out.strip():
                bad.append(f"генератор на seed {seed}: {r.status}, {last_line(r.err) or 'пустой вывод'}")
                continue
            if vcode:
                vr = run([PYTHON, v.name], r.out, SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
                if vr.status != "OK":
                    bad.append(f"генератор на seed {seed} выдал тест, который не прошёл валидатор "
                               f"({last_line(vr.err or vr.out)}):\n```\n{r.out[:600]}```")
                    continue
            ref = run(ref_cmd, r.out, SPEC_CHECK_TIMEOUT)
            if ref.status != "OK":
                bad.append(f"правильное решение падает на тесте генератора (seed {seed}): {last_line(ref.err)}. "
                           f"Значит тест нарушает условие, а валидатор это пропустил: почини оба.\n"
                           f"```\n{r.out[:600]}```")
                continue
            outs.add(r.out)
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
        if len(bad) > SPEC_GEN_MAX_BAD:
            gp.append(bad[0])
        if not gp and len(outs) < SPEC_MIN_UNIQUE:
            gp.append(f"генератор почти не меняется: {len(outs)} разных тестов на {SPEC_GEN_SEEDS} seed. "
                      "Генерируй параметры "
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
                r = run([PYTHON, f.name], inp, SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
                if r.status != "OK":
                    why = "таймаут" if r.status == "TLE" else last_line(r.err or r.out) or f"код {r.code}"
                    vp.append(f"Валидатор отклонил пример {i} из условия, хотя он заведомо корректен:\n"
                              f"```\n{inp[:1500]}```\n"
                              f"Причина: {why}")
            r = run([PYTHON, f.name], "", SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
            if r.status == "OK":
                vp.append("Валидатор принял пустой тест, значит он почти ничего не проверяет")
        finally:
            Path(f.name).unlink(missing_ok=True)

    if not exs:
        return vp, cp
    ref_cmd = command(source(task, "correct"))
    refs = [run(ref_cmd, inp, SPEC_CHECK_TIMEOUT).out for inp, _ in exs]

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
