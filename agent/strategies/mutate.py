"""Мутационная фаза: мутанты тестов генератора задачи против оставшихся решений. Без LLM.

Стресс находит редкие ошибки лотерейно: 6-1 его генератор ломает на 1 seed из 1500. Ошибки на равных значениях,
соседних числах и границах лежат рядом с обычными тестами, поэтому здесь каждый тест генератора даёт несколько
мутантов. Как мутировать, описано в services/mutator.py; общий учёт со стрессом в strategies/stress.py.
"""
from __future__ import annotations

from pathlib import Path

from agent.config import GENERATOR_FILE
from agent.judge import Judge
from agent.logger import console
from agent.models import Hypothesis, HypResult
from agent.problem import readable_artifact
from agent.services.mutator import mutation_generator
from agent.strategies.stress import search_with_generator


def mutate(j: Judge, broken: set, workdir: Path, *, tests: int, time_budget: float, workers: int, save: bool,
           trust_wa: bool, force_save: bool | set[str] = False, targets: list[str] | None = None,
           first_seed: int = 1, log=console) -> HypResult | None:
    gen = readable_artifact(j.task, GENERATOR_FILE)
    if not gen.exists():
        return None
    return search_with_generator(j, mutation_generator(gen), "mutate", "мутации", broken, workdir, tests=tests,
                                 time_budget=time_budget, workers=workers, save=save, trust_wa=trust_wa,
                                 force_save=force_save, targets=targets, first_seed=first_seed, log=log,
                                 hyp=Hypothesis(0, "mutate", "WA", "мутации тестов генератора задачи"))
