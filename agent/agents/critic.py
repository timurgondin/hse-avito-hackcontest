"""Критик проверяет и уточняет нумерованные гипотезы Аналитика."""
from __future__ import annotations

from agent import llm, prompts
from agent.agents.analyst import format_hypothesis
from agent.agents.context import context
from agent.config import CRITIC_TOKENS, Config
from agent.judge import Judge
from agent.models import Hypothesis
from agent.parsing import parse_hypotheses


def critic(j: Judge, k: str, hyps: list[Hypothesis], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    """Отсекает правдоподобные, но семантически ложные объяснения до написания генератора."""
    listing = "\n\n".join(format_hypothesis(h) for h in hyps)
    prompt = prompts.HYPOTHESIS_CRITIC.format(**context(j, k), hyps=listing, n_hyp=len(hyps))
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=CRITIC_TOKENS, tag=tag)
    reviewed = parse_hypotheses(text, with_code=False, preserve_indices=True)
    if not reviewed:
        return hyps, usage, text
    # Критик обязан сохранить номер исходной гипотезы. Не сопоставляем их по позиции: если он отбросил или
    # переставил блок, construction другой причины нельзя незаметно приклеить к оставшейся.
    original = {h.idx: h for h in hyps}
    accepted, seen_idx = [], set()
    for new in reviewed:
        old = original.get(new.idx)
        if old is None or new.idx in seen_idx:
            continue
        new.trigger = new.trigger or old.trigger
        new.mechanism = new.mechanism or old.mechanism
        new.construction = new.construction or old.construction
        new.cost = new.cost or old.cost
        accepted.append(new)
        seen_idx.add(new.idx)
    return accepted or hyps, usage, text
