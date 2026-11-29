"""Один раунд по выбранной паре: гипотезы, генераторы, проверка, мутации вокруг тестов гипотезы и память."""
from __future__ import annotations

import threading
import time
from dataclasses import asdict
from pathlib import Path

from agent.agents.analyst import analyst, complete_hypothesis
from agent.agents.critic import critic
from agent.agents.generator import oneshot, repair_feedback, repair_generator, writer
from agent.config import Config
from agent.judge import Judge
from agent.logger import console
from agent.models import Hypothesis, HypResult
from agent.services.executor import execute
from agent.services.mutator import mutation_generator
from agent.services.planner import route
from agent.services.shrink import shrink_hint


def round_(j: Judge, k: str, rnd: int, memory: list[dict], broken: set, workdir: Path, cfg: Config,
           trust_wa: bool, lock: threading.Lock, others: list[str] | None = None,
           force_save: bool | set[str] | None = None, log=console) -> dict:
    """Один раунд атаки на пару (j.n, k). Возвращает запись для лога; memory пополняется итогами гипотез."""
    workdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    base = f"{j.n}-{k} r{rnd}"
    tokens = 0
    writer_finish: dict[int, str] = {}
    if cfg.oneshot:
        hyps, u, text = oneshot(j, k, memory, cfg, f"oneshot {base}")
        tokens += u.get("total_tokens", 0)
        (workdir / f"r{rnd}-oneshot.md").write_text(text, encoding="utf-8")
    else:
        hint_file = workdir / "shrink-hint.txt"
        if cfg.shrink and not hint_file.exists():
            hint_file.write_text(shrink_hint(j, k, workdir / "shrink", log=log), encoding="utf-8")
        extra = hint_file.read_text(encoding="utf-8") if cfg.shrink and hint_file.exists() else ""
        hyps, u, text = analyst(j, k, memory, cfg, f"analyst {base}", extra_signals=extra)
        tokens += u.get("total_tokens", 0)
        (workdir / f"r{rnd}-analyst.md").write_text(text, encoding="utf-8")
        if hyps:
            if cfg.critic:
                hyps, uc, critique = critic(j, k, hyps, cfg, f"critic {base}")
                tokens += uc.get("total_tokens", 0)
                (workdir / f"r{rnd}-critic.md").write_text(critique, encoding="utf-8")

    others = (others if others is not None else [x for x in j.wrong if x != k]) if cfg.cross else []
    force_save = cfg.force_save if force_save is None else force_save
    results = []
    repairs_used = 0

    def remember(h: Hypothesis, r: HypResult) -> None:
        rd = asdict(r)
        results.append(rd)
        memory.append({
            "cls": rd["cls"], "type": rd["type"], "trigger": rd["trigger"], "checker_rev": j.checker_rev,
            "mechanism": h.mechanism, "construction": h.construction, "cost": h.cost,
            **{key: rd[key] for key in ("tests", "dups", "verdicts", "gen_errors", "gen_error",
                                        "analysis_error", "sample_ok",
                                        "max_cpu", "ref_cpu_at_max", "max_input_bytes", "best_input_bytes",
                                        "best_seed", "tle_checks", "tle_confirmed", "invalid_why", "bad_why",
                                        "needs_repair", "repair_reason")},
        })

    def report(h: Hypothesis, r: HypResult, suffix: str = "") -> None:
        verd = ", ".join(f"{v} {c}" for v, c in sorted(r.verdicts.items(), key=lambda x: -x[1]))
        hacks = "  ".join(f"HACK {j.n}-{x} {d['verdict']}" for x, d in r.hacked.items())
        why = r.analysis_error or (r.gen_error if r.gen_errors and not r.tests else r.stop)
        if r.needs_repair:
            why = (why + "; " if why else "") + "нужен ремонт"
        log(f"{base}  гипотеза {h.idx} [{h.cls}/{h.type}]{suffix} {r.tests:>3} тестов [{verd}] "
            f"{r.seconds}s ({why})  {hacks}  | {h.trigger[:70]}")

    def repair(h: Hypothesis, r: HypResult) -> str:
        nonlocal repairs_used, tokens
        feedback = repair_feedback(r, j)
        if writer_finish.get(h.idx) == "length":
            feedback += "\nОтвет Writer был обрезан по лимиту: не продолжай рассуждение, сразу выведи компактный код."
        repaired, ur, repair_text = repair_generator(j, k, h, feedback, f"repair {base} h{h.idx}")
        repairs_used += 1
        tokens += ur.get("total_tokens", 0)
        (workdir / f"r{rnd}-h{h.idx}-repair.md").write_text(repair_text, encoding="utf-8")
        return repaired

    def search_around(h: Hypothesis, r: HypResult, name: str) -> None:
        """Мутации вокруг валидных тестов генератора гипотезы. Writer часто печатает один почти нужный вход."""
        if not cfg.mutate or k in broken or h.type == "TLE" or h.cls == "tle":
            return
        if r.tests <= r.verdicts.get("INVALID", 0) + r.verdicts.get("BAD_TEST", 0):
            return  # ни одного валидного теста: мутировать нечего, это дело ремонта
        m = execute(j, mutation_generator(workdir / f"{name}.py"), f"{name}-mutate", k, broken, workdir,
                    others=others, save=cfg.save, trust_wa=trust_wa, force_save=force_save, hyp=h, lock=lock,
                    max_tests=cfg.max_tests, workers=cfg.workers, time_budget=cfg.mutate_time)
        m.cls, m.via = "mutate", "around"  # в статистике классов мутации отдельно от гипотез
        # окрестность тестов гипотезы тоже проверена; недопустимые мутанты ничего не доказывают. Пишем и в память,
        # и в лог раунда, чтобы Аналитик и agent.report видели один и тот же статус гипотезы
        results[-1]["mutated"] = memory[-1]["mutated"] = (m.tests - m.verdicts.get("INVALID", 0)
                                                          - m.verdicts.get("BAD_TEST", 0))
        results.append(asdict(m))
        report(h, m, " mutate")

    for h in hyps:
        if cfg.hard_stop and time.time() > cfg.hard_stop:
            log(f"{base}  гипотеза {h.idx}: пропускаю, время запуска на исходе")
            break
        repaired_first = False
        if not cfg.oneshot:
            if not complete_hypothesis(h):
                r = HypResult(h.idx, h.cls, h.type, h.trigger,
                              analysis_error="ответ аналитика обрезан: нет trigger или construction",
                              stop="неполная гипотеза")
                remember(h, r)
                report(h, r)
                continue
            h.code, u2, text2 = writer(j, k, h, cfg, f"writer {base} h{h.idx}")
            tokens += u2.get("total_tokens", 0)
            writer_finish[h.idx] = u2.get("finish", "")
            (workdir / f"r{rnd}-h{h.idx}-writer.md").write_text(text2, encoding="utf-8")
        if not h.code:
            r = HypResult(h.idx, h.cls, h.type, h.trigger, gen_errors=1,
                          gen_error="Writer не вернул исходный код Python", needs_repair=True,
                          repair_reason="Writer не вернул исполняемый генератор")
            if not cfg.repair or repairs_used >= cfg.repair_limit:
                remember(h, r)
                report(h, r)
                continue
            repaired = repair(h, r)
            if not repaired:
                r.gen_error = "repair тоже не вернул блок Python"
                remember(h, r)
                report(h, r)
                continue
            h.code = repaired
            repaired_first = True
        p = route(h.cls if h.type != "TLE" else "tle", cfg)
        r = execute(j, h.code, f"r{rnd}-h{h.idx}", k, broken, workdir, others=others, save=cfg.save,
                    trust_wa=trust_wa, force_save=force_save, hyp=h, lock=lock, **p)
        r.via = "repair" if repaired_first else ("oneshot" if cfg.oneshot else "writer")
        remember(h, r)
        report(h, r)
        if k in broken:
            break
        search_around(h, r, f"r{rnd}-h{h.idx}")
        if k in broken:
            break
        if (cfg.repair and repairs_used < cfg.repair_limit and r.needs_repair
                and not (cfg.hard_stop and time.time() > cfg.hard_stop)):
            repaired = repair(h, r)
            if repaired:
                h.code = repaired
                repaired_result = execute(j, h.code, f"r{rnd}-h{h.idx}-repair", k, broken, workdir,
                                          others=others, save=cfg.save, trust_wa=trust_wa,
                                          force_save=force_save, hyp=h, lock=lock, **p)
                repaired_result.via = "repair"
                remember(h, repaired_result)
                report(h, repaired_result, " repair")
                search_around(h, repaired_result, f"r{rnd}-h{h.idx}-repair")
            else:
                note = "repair не вернул блок Python"
                r.gen_error = (r.gen_error + "; " if r.gen_error else "") + note
                r.repair_reason = (r.repair_reason + "; " if r.repair_reason else "") + note
                # Первый результат уже попал в event/memory; обновляем и его снимок, чтобы следующий раунд
                # видел, что ремонт был запрошен, но модель не вернула код.
                results[-1]["gen_error"] = r.gen_error
                results[-1]["repair_reason"] = r.repair_reason
                memory[-1]["gen_error"] = r.gen_error
                memory[-1]["repair_reason"] = r.repair_reason
        if k in broken:
            break
    return {"task": j.n, "k": k, "round": rnd, "mode": "oneshot" if cfg.oneshot else "analyst+writer",
            "cot": cfg.cot, "experts": cfg.experts, "critic": cfg.critic and not cfg.oneshot,
            "repair": cfg.repair, "repair_limit": cfg.repair_limit, "tokens": tokens,
            "hypotheses": [{"idx": h.idx, "cls": h.cls, "type": h.type, "trigger": h.trigger,
                              "mechanism": h.mechanism, "construction": h.construction, "cost": h.cost,
                              "has_code": bool(h.code)}
                           for h in hyps],
            "results": results, "hacked": k in broken, "seconds": round(time.time() - t0, 1)}
