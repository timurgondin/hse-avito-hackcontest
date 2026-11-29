"""Самопроверка валидатора, генератора и чекера на эталонном решении."""
from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path

from agent.config import (SPEC_CHECK_TIMEOUT, SPEC_GEN_FIRST_FAIL, SPEC_GEN_MAX_BAD, SPEC_GEN_MAX_MEDIAN_BYTES,
                          SPEC_GEN_MIN_GOOD, SPEC_GEN_SEEDS, SPEC_MIN_UNIQUE_SHARE, SPEC_PADDED_BYTES)
from agent.judge import PYTHON, TOOL_ENV, command, last_line, run, same_tokens
from agent.problem import examples, input_limit, source, statement


# Замечание, а не отказ: судья всё равно убирает выдуманный лимит размера (judge.core.strip_size_checks).
PADDED_PROBLEM = "Валидатор отклонил пример 1 из условия, к последней строке которого добавлены пробелы"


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
              ccode: str | None = None) -> tuple[list[str], list[str], list[str]]:
    """(проблемы генератора, мелкие замечания к генератору, проблемы checker'а на тестах генератора).

    Генератор с проблемой непригоден. С замечаниями (часть seed плохая, тесты крупные) он годен: плохие seed стресс
    отсеет валидатором, а без генератора задача теряет стресс и мутации целиком (финал: задачи 1, 3, 4 из-за 4+
    плохих seed из 30). Замечания уходят модели на починку, пока есть попытки.
    """
    if gcode is None:
        return ["нет блока ```python gen"], [], []
    gp: list[str] = []
    soft: list[str] = []
    cp: list[str] = []
    sizes: list[int] = []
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
            if len(bad) == seed - 1 and seed > SPEC_GEN_FIRST_FAIL:  # первые seed все плохие: дальше то же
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
            sizes.append(len(r.out.encode()))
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
        good = len(sizes)
        if len(bad) > SPEC_GEN_MAX_BAD or good < SPEC_GEN_MIN_GOOD:
            gp.append(f"годный тест только в {good} из {good + len(bad)} проверенных seed. Пример: {bad[0]}"
                      if bad else f"годный тест только в {good} seed")
        elif bad:
            soft.append(f"{len(bad)} из {good + len(bad)} seed дают негодный тест. Пример: {bad[0]}")
        if not gp and len(outs) < SPEC_MIN_UNIQUE_SHARE * good:
            gp.append(f"генератор почти не меняется: {len(outs)} разных тестов на {good} годных seed. "
                      "Генерируй параметры "
                      f"случайно, а не выбирай тест из фиксированного списка")
        if not gp and sizes:
            median = sorted(sizes)[len(sizes) // 2]
            if median > SPEC_GEN_MAX_MEDIAN_BYTES:
                soft.append(f"тесты крупные: медиана {median} байт. Стресс сравнивает тысячи тестов, а ошибки чаще "
                            "видны на маленьких: в большинстве seed делай размеры 1..8 (иногда до 30), "
                            "значения бери и малые, и граничные")
    finally:
        Path(g.name).unlink(missing_ok=True)
        Path(v.name).unlink(missing_ok=True)
    return gp, soft, cp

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
                              f"Причина: {why}. Если это свойство, которое задача просит проверить или вычислить "
                              f"(ответ на примере может быть NO), убери его из валидатора: он проверяет только "
                              f"ограничения входа")
            r = run([PYTHON, f.name], "", SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
            if r.status == "OK":
                vp.append("Валидатор принял пустой тест, значит он почти ничего не проверяет")
            if exs and input_limit(task) is None:
                # Модель любит ограничивать размер входа 1 МБ, которого в условии нет: тогда любой максимальный
                # тест (TLE) становится INVALID. Пример с хвостом пробелов в 2 МБ такой лимит сразу выдаёт.
                inp = exs[0][0]
                padded = inp.rstrip("\n") + " " * SPEC_PADDED_BYTES + "\n"
                plain_ok = run([PYTHON, f.name], inp, SPEC_CHECK_TIMEOUT, env=TOOL_ENV).status == "OK"
                r = run([PYTHON, f.name], padded, SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
                if plain_ok and r.status != "OK":
                    why = "таймаут" if r.status == "TLE" else last_line(r.err or r.out) or f"код {r.code}"
                    vp.append(f"{PADDED_PROBLEM} "
                              f"(всего ~{SPEC_PADDED_BYTES // 10**6} МБ). Причина: {why}. В условии НЕТ лимита на "
                              "размер входа, а пробелы в конце строк допустимы: убери проверку размера входа "
                              "(максимальный тест занимает мегабайты) и не отклоняй хвостовые пробелы")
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
