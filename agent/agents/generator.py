"""Запросы Writer, ремонта генератора и однозапросной стратегии."""
from __future__ import annotations

from agent import llm, prompts
from agent.agents.analyst import format_hypothesis, format_memory
from agent.agents.context import context, generator_context
from agent.config import (GENERATOR_TEMPERATURE, ONESHOT_TOKENS, REPAIR_TOKENS, REPAIR_VALIDATOR_CHARS,
                          WRITER_TOKENS, Config)
from agent.judge import Judge
from agent.models import Hypothesis, HypResult
from agent.parsing import extract_generator_code, parse_hypotheses, strip_label


def writer(j: Judge, k: str, h: Hypothesis, cfg: Config, tag: str) -> tuple[str, dict, str]:
    advice = prompts.GENERATOR_ADVICE.get(h.cls, "") if cfg.experts else ""
    prompt = prompts.WRITER.format(**generator_context(j), hypothesis=format_hypothesis(h), advice=advice)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=WRITER_TOKENS,
                          temperature=GENERATOR_TEMPERATURE, tag=tag)
    return extract_generator_code(text), usage, text

def repair_feedback(r: HypResult, j: Judge) -> str:
    verdicts = ", ".join(f"{name}: {count}" for name, count in sorted(r.verdicts.items())) or "нет"
    return "\n".join((
        f"причина ремонта: {r.repair_reason or 'генератор не дал проверяемого результата'}",
        f"тестов: {r.tests}; дубликатов: {r.dups}; ошибок генератора: {r.gen_errors}",
        f"ошибка генератора: {r.gen_error or 'нет'}",
        f"вердикты основной цели: {verdicts}",
        f"максимум CPU неверного: {r.max_cpu:.3f} с; эталона: {r.ref_cpu_at_max:.3f} с; TL: {j.tl:g} с",
        f"размер самого медленного входа: {r.best_input_bytes} байт; максимум среди входов: {r.max_input_bytes} байт",
        f"подтверждённых TLE-серий: {r.tle_confirmed}; проверочных запусков: {r.tle_checks}; "
        f"validator: {r.invalid_why or 'принимал'}",
    )) + (f"\nначало отклонённого валидатором теста:\n```\n{r.invalid_sample}\n```" if r.invalid_sample else "")

def repair_generator(j: Judge, k: str, h: Hypothesis, feedback: str, tag: str) -> tuple[str, dict, str]:
    """Один короткий повтор Writer-а для той же причины, без пересылки его многотысячестрокового мусора."""
    validator = ""
    if "валид" in feedback and j.validator is not None:  # тест отклонён: точные правила входа важнее пересказа условия
        code = j.validator.read_text(encoding="utf-8")[:REPAIR_VALIDATOR_CHARS]
        validator = f"\n## validator.py, который проверяет каждый тест\n```python\n{code}\n```\n"
    prompt = prompts.GENERATOR_REPAIR.format(**generator_context(j), hypothesis=format_hypothesis(h),
                                             feedback=feedback, validator=validator)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=REPAIR_TOKENS,
                          temperature=GENERATOR_TEMPERATURE, tag=tag)
    return extract_generator_code(text), usage, text

def oneshot(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
    prompt = prompts.ONESHOT.format(**context(j, k), memory=mem, n_hyp=cfg.n_hyp,
                                    reasoning=prompts.REASONING_COT if cfg.cot else prompts.REASONING_NONE)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=ONESHOT_TOKENS, tag=tag)
    hyps = parse_hypotheses(text, with_code=True)[: cfg.n_hyp]
    for h in hyps:
        h.code = strip_label(h.code)
    return hyps, usage, text
