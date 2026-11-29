"""Построение и кэширование артефактов задачи через Spec-агента."""
from __future__ import annotations

import json
from pathlib import Path

from agent import llm, prompts
from agent.config import (CHECKER_FILE, CHECKER_REPAIR_TOKENS, GENERATOR_FILE, SPEC_FILE, SPEC_MAX_REPAIRS,
                          SPEC_TOKENS, VALIDATOR_FILE)
from agent.logger import console
from agent.parsing import _blocks, parse_spec as parse
from agent.problem import artifact_path, readable_artifact, statement
from agent.services.spec_check import PADDED_PROBLEM, _load_check, check_gen, selfcheck

CASE_CHARS = 1500
SPEC_SOFT_REPAIRS = 1


def build(task: Path, force: bool = False, log=console) -> dict:
    """Готовит validator/checker для задачи. Возвращает {"multi", "validator", "checker", "tokens", "cached"}."""
    cached = readable_artifact(task, SPEC_FILE)
    if cached.exists() and not force:
        return {**json.loads(cached.read_text()), "tokens": 0, "cached": True}
    meta_path = artifact_path(task, SPEC_FILE)
    meta_path.parent.mkdir(exist_ok=True)
    # Удаляем кэш перед пересборкой, чтобы после обрыва по квоте Spec начался заново.
    meta_path.unlink(missing_ok=True)

    msgs = [{"role": "user", "content": prompts.SPEC.format(statement=statement(task))}]
    tokens, multi, vcode, gcode, ccode = 0, None, None, None, None
    vp, gp, cp = ["не запускали"], [], []
    best: dict[str, str] = {}  # последняя версия каждого файла, прошедшая самопроверку: починка может сломать
    for attempt in range(1 + SPEC_MAX_REPAIRS):
        text, usage = llm.ask(msgs, max_tokens=SPEC_TOKENS, tag=f"spec {task.name} #{attempt}")
        tokens += usage.get("total_tokens", 0)
        m, v, g, c = parse(text)
        multi = m if m is not None else multi
        # при починке модель может прислать только исправленные блоки
        vcode, gcode, ccode = v or vcode, g or gcode, c or ccode
        vp, cp = selfcheck(task, multi, vcode, ccode)
        vsoft = [p for p in vp if p.startswith(PADDED_PROBLEM)]
        vp = [p for p in vp if not p.startswith(PADDED_PROBLEM)]
        gp, gsoft, cp_gen = check_gen(task, gcode, vcode if not vp else None, ccode if not cp else None)
        gsoft = vsoft + gsoft
        cp += cp_gen
        if not vp and vcode:
            best["validator"] = vcode
        if not gp and gcode and not vp:
            best["gen"] = gcode
        if not cp and ccode:
            best["checker"] = ccode
        ok = lambda probs: "ok" if not probs else "FAIL"  # noqa: E731
        log(f"[{task.name}] spec #{attempt}: multi={multi} validator={ok(vp)} "
            f"gen={ok(gp)}{' (замечания)' if gsoft and not gp else ''} "
            f"checker={'нет' if ccode is None and not cp else ok(cp)} ({usage.get('total_tokens', 0)} ток.)")
        if not vp and not gp and not cp and (not gsoft or attempt >= SPEC_SOFT_REPAIRS):
            break  # замечания чиним не больше одного раза: Spec-ответ длинный, а время запуска ограничено
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": prompts.SPEC_REPAIR.format(
                     problems="\n".join(f"- {p}" for p in vp + gp + gsoft + cp))}]
    # Берём годную версию, даже если последняя починка её сломала.
    if vp and "validator" in best:
        vcode, vp = best["validator"], []
    if gp and "gen" in best:
        gcode, gp = best["gen"], []
    if cp and "checker" in best:
        ccode, cp = best["checker"], []

    for name in (VALIDATOR_FILE, GENERATOR_FILE, CHECKER_FILE):
        artifact_path(task, name).unlink(missing_ok=True)
    if gcode is not None and gp:  # для разбора: почему задача осталась без стресса
        artifact_path(task, "gen.rejected.py").write_text(gcode, encoding="utf-8")
    has_v = vcode is not None and not vp
    has_g = gcode is not None and not gp
    has_c = ccode is not None and not cp
    if has_v:
        artifact_path(task, VALIDATOR_FILE).write_text(vcode, encoding="utf-8")
    if has_g:
        artifact_path(task, GENERATOR_FILE).write_text(gcode, encoding="utf-8")
    if has_c:
        artifact_path(task, CHECKER_FILE).write_text(ccode, encoding="utf-8")
    need_checker = bool(multi) or any("отличается" in p for p in cp)
    meta = {"multi": need_checker, "validator": has_v, "gen": has_g, "checker": has_c,
            "problems": vp + gp + cp, "notes": gsoft}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if vp:
        log(f"[{task.name}] ВНИМАНИЕ: валидатор не прошёл самопроверку, тесты не будут проверяться на ограничения")
    if gp:
        log(f"[{task.name}] ВНИМАНИЕ: генератора для стресса нет, стресс-фаза пропускается")
    if need_checker and not has_c:
        log(f"[{task.name}] ВНИМАНИЕ: ответ неединственный, а checker'а нет: WA засчитывать не будем, только RE/TLE")
    return {**meta, "tokens": tokens, "cached": False}


def _check_candidate(task: Path, ccode: str, cases: list[tuple[str, str]]) -> list[str]:
    """Проблемы нового checker'а: примеры условия (как в Spec) и тесты, где старый отверг вывод эталона."""
    _, problems = selfcheck(task, True, None, ccode)
    try:
        check = _load_check(ccode)
    except Exception as e:  # noqa: BLE001
        return problems + [f"checker не загружается: {type(e).__name__}: {e}"]
    for i, (inp, ref) in enumerate(cases, 1):
        for cand, want in ((ref, True), ("", False)):
            try:
                got = bool(check(inp, cand, ref))
            except Exception as e:  # noqa: BLE001
                got = False if not want else f"исключение {type(e).__name__}: {e}"
            if got is not want:
                what = "вывод правильного решения" if cand else "пустой вывод"
                problems.append(f"на тесте {i}: {what} дал {got}, а должен {want}")
    return [p for p in problems if "нет блока" not in p]


def _format_cases(cases: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"### Тест {i}\n```\n{inp[:CASE_CHARS]}```\nВывод эталона (верный):\n```\n{ref[:CASE_CHARS]}```"
                       for i, (inp, ref) in enumerate(sorted(cases, key=lambda c: len(c[0]))[:3], 1))


def repair_checker(task: Path, cases: list[tuple[str, str]], log=console) -> tuple[str | None, int]:
    """Чинит checker, который отверг вывод эталона во время прогона. (новый код или None, токены).

    Новый checker обязан принять вывод эталона на примерах и на всех этих тестах и отвергнуть пустой вывод. Только
    тогда он заменяет artifacts/checker.py, а checker_rev в spec.json растёт: старые CHECKER_ERROR в памяти раундов
    к нему больше не относятся."""
    path = readable_artifact(task, CHECKER_FILE)
    if not path.exists() or not cases:
        return None, 0
    old = path.read_text(encoding="utf-8")
    msgs = [{"role": "user", "content": prompts.CHECKER_REPAIR.format(
        statement=statement(task), checker=old, cases=_format_cases(cases))}]
    tokens = 0
    for attempt in range(2):
        text, usage = llm.ask(msgs, max_tokens=CHECKER_REPAIR_TOKENS, tag=f"checker {task.name} #{attempt}")
        tokens += usage.get("total_tokens", 0)
        _, _, _, ccode = parse(text)
        if ccode is None:
            blocks = [code for _, code in _blocks(text)]
            ccode = blocks[-1] if blocks else None
        problems = _check_candidate(task, ccode, cases) if ccode else ["нет блока ```python с checker"]
        log(f"[{task.name}] ремонт checker #{attempt}: {'ok' if not problems else 'FAIL: ' + problems[0][:120]}")
        if not problems:
            path.write_text(ccode, encoding="utf-8")
            meta_path = readable_artifact(task, SPEC_FILE)
            meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
            meta["checker_rev"] = int(meta.get("checker_rev", 0)) + 1
            meta["checker"] = True
            meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
            return ccode, tokens
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": "Проверка нового checker'а нашла проблемы:\n"
                                             + "\n".join(f"- {p}" for p in problems[:5])
                                             + "\nИсправь и выведи `### checker.py` с полным кодом."}]
    return None, tokens
