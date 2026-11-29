"""Бесплатный поиск фазы 0: генератор задачи против оставшихся решений.

stress() гоняет gen.py как есть; strategies/mutate.py гоняет через ту же функцию мутанты его тестов.
"""
from __future__ import annotations

from pathlib import Path

from agent.config import GENERATOR_FILE
from agent.judge import Judge
from agent.logger import console
from agent.models import Hypothesis, HypResult
from agent.problem import readable_artifact
from agent.services.executor import execute


def search_with_generator(j: Judge, code: str, name: str, label: str, broken: set, workdir: Path, *, tests: int,
                          time_budget: float, workers: int, save: bool, trust_wa: bool,
                          force_save: bool | set[str] = False, targets: list[str] | None = None,
                          first_seed: int = 1, log=console, hyp: Hypothesis | None = None) -> HypResult | None:
    workdir.mkdir(parents=True, exist_ok=True)
    candidates = targets if targets is not None else list(j.wrong)
    others = [k for k in candidates if k in j.wrong and k not in broken]
    if not others:
        return None
    r = execute(j, code, name, None, broken, workdir, others=others,
                max_tests=tests, time_budget=time_budget, workers=workers, save=save, trust_wa=trust_wa,
                force_save=force_save, first_seed=first_seed, hyp=hyp)
    hacks = "  ".join(f"HACK {j.n}-{x} {d['verdict']}" for x, d in r.hacked.items())
    log(f"[{j.n}] {label}: {r.tests} тестов за {r.seconds}s ({r.stop})  {hacks or 'без взломов'}")
    if r.suspect:
        log(f"[{j.n}] checker отверг вывод эталона {r.verdicts.get('CHECKER_ERROR', 0)} раз, WA не сохраняю: "
            f"{', '.join(f'{j.n}-{x}' for x in r.suspect)} (перегенерируй checker: --tasks {j.n} --respec)")
    return r


def stress(j: Judge, broken: set, workdir: Path, *, tests: int, time_budget: float, workers: int, save: bool,
           trust_wa: bool, force_save: bool | set[str] = False, targets: list[str] | None = None,
           first_seed: int = 1, log=console) -> HypResult | None:
    gen = readable_artifact(j.task, GENERATOR_FILE)
    if not gen.exists():
        return None
    return search_with_generator(j, gen.read_text(encoding="utf-8"), "stress", "стресс", broken, workdir,
                                 tests=tests, time_budget=time_budget, workers=workers, save=save,
                                 trust_wa=trust_wa, force_save=force_save, targets=targets,
                                 first_seed=first_seed, log=log)
