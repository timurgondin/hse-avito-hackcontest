"""Построение и кэширование артефактов задачи через Spec-агента."""
from __future__ import annotations

import json
from pathlib import Path

from agent import llm, prompts
from agent.config import SPEC_MAX_REPAIRS, SPEC_TOKENS
from agent.logger import console
from agent.parsing import parse_spec as parse
from agent.problem import statement
from agent.services.spec_check import check_gen, selfcheck


def build(task: Path, force: bool = False, log=console) -> dict:
    """Готовит validator/checker для задачи. Возвращает {"multi", "validator", "checker", "tokens", "cached"}."""
    meta_path = task / "spec.json"
    if meta_path.exists() and not force:
        return {**json.loads(meta_path.read_text()), "tokens": 0, "cached": True}
    # Удаляем кэш перед пересборкой, чтобы после обрыва по квоте Spec начался заново.
    meta_path.unlink(missing_ok=True)

    msgs = [{"role": "user", "content": prompts.SPEC.format(statement=statement(task))}]
    tokens, multi, vcode, gcode, ccode = 0, None, None, None, None
    vp, gp, cp = ["не запускали"], [], []
    for attempt in range(1 + SPEC_MAX_REPAIRS):
        text, usage = llm.ask(msgs, max_tokens=SPEC_TOKENS, tag=f"spec {task.name} #{attempt}")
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
