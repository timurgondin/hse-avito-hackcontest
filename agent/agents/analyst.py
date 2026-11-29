"""Аналитик, проверка полноты гипотез и форматирование памяти."""
from __future__ import annotations

from agent import llm, prompts
from agent.agents.context import context
from agent.config import ANALYST_TOKENS, MEMORY_LOW_TEST_COUNT, SALVAGE_TOKENS, SINGLE_TEST_DUP_LIMIT, Config
from agent.judge import Judge
from agent.models import Hypothesis
from agent.parsing import parse_hypotheses


def format_hypothesis(h: Hypothesis) -> str:
    """Один машиночитаемый блок: Writer и repair не должны терять доказательство аналитика."""
    return "\n".join((
        f"### Гипотеза {h.idx}",
        f"class: {h.cls}",
        f"type: {h.type}",
        f"trigger: {h.trigger or 'не указан'}",
        f"mechanism: {h.mechanism or 'не указан'}",
        f"construction: {h.construction or 'не указана'}",
        f"cost: {h.cost or 'не указана'}",
    ))

# Статус каждой проверенной гипотезы. Их смысл и что с ними делать объясняет промпт prompts/memory.md.
REFUTED, UNTESTED, INFEASIBLE, UNRELIABLE = "ОПРОВЕРГНУТА", "НЕ ПРОВЕРЕНА", "НЕДОПУСТИМА", "НЕДОСТОВЕРНО"


def memory_status(r: dict) -> tuple[str, str]:
    """(статус, что произошло) по итогу проверки гипотезы. Единственное место, где исход превращается в вывод."""
    tests, verdicts = r["tests"], r["verdicts"]
    if r.get("analysis_error"):
        return UNTESTED, f"аналитик не дал пригодной конструкции: {r['analysis_error']}"
    if r["gen_errors"] and not tests and r.get("gen_error", "").startswith("INPUT_LIMIT:"):
        return INFEASIBLE, f"construction не помещается в лимит размера входа: {r['gen_error']}"
    if r["gen_errors"] and not tests:
        return UNTESTED, f"генератор не дал ни одного теста: {r['gen_error']}"
    if tests and verdicts.get("INVALID", 0) == tests:
        return INFEASIBLE, f"валидатор отклонил все тесты: {r['invalid_why']}"
    if r["bad_why"] and verdicts.get("BAD_TEST", 0) * 2 >= tests:
        return INFEASIBLE, f"на этих тестах падает или не укладывается правильное решение: {r['bad_why']}"
    if verdicts.get("CHECKER_ERROR", 0):
        return UNRELIABLE, f"checker дал ошибку на {verdicts['CHECKER_ERROR']} тестах"
    v = ", ".join(f"{k} {c}" for k, c in verdicts.items())
    seen = f"{tests} тестов, вердикты [{v}]"
    if r.get("mutated"):
        return REFUTED, f"{seen}; ещё {r['mutated']} допустимых мутантов этих тестов (равные числа, ±1, 0/1/2) тоже прошли"
    if tests <= MEMORY_LOW_TEST_COUNT and r.get("dups", 0) >= SINGLE_TEST_DUP_LIMIT:
        return UNTESTED, f"{seen}; генератор печатал один и тот же тест при любом seed"
    if (r["type"] == "TLE" or r["cls"] == "tle") and r.get("needs_repair"):
        return UNTESTED, f"{seen}; время не набрано: {r.get('repair_reason', '')}"
    return REFUTED, seen


def format_memory(results: list[dict], tl: float) -> str:
    lines = []
    for r in results:
        status, what = memory_status(r)
        line = f"- {status} [{r['cls']}/{r['type']}] {r['trigger'] or 'без описания'} → {what}"
        if (r["type"] == "TLE" or r["cls"] == "tle") and status != INFEASIBLE:
            if r["tests"]:
                line += (f"; максимум времени неправильного {r['max_cpu']:.2f} с "
                         f"(правильное {r['ref_cpu_at_max']:.2f} с) при TL {tl} с, "
                         f"размер {r.get('best_input_bytes', 0)} байт")
            if r.get("tle_checks"):
                line += (f"; подтверждённых TLE-серий: {r.get('tle_confirmed', 0)}, "
                         f"проверочных запусков: {r['tle_checks']}")
        if status == REFUTED and r["sample_ok"]:
            line += f"; пример теста, где ответы совпали: {' / '.join(r['sample_ok'].strip().splitlines())[:200]}"
        details = [f"механизм: {r['mechanism']}"] if r.get("mechanism") else []
        if r.get("construction"):
            details.append(f"конструкция: {r['construction']}")
        if details:
            line += f" ({'; '.join(details)})"
        lines.append(line)
    return "\n".join(lines)

def complete_hypothesis(h: Hypothesis) -> bool:
    """Нельзя тратить Writer-вызов на ответ аналитика без конструкции входа.

    Нужны trigger и construction: по ним Writer строит вход. Без mechanism и cost гипотеза всё ещё проверяема;
    раньше их отсутствие (ответ обрезан на второй гипотезе) выкидывало 14 гипотез за прогон финала."""
    required = (h.trigger, h.construction)
    return all(x and not x.lower().startswith("не указан") for x in required)

def analyst(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str,
            extra_signals: str = "") -> tuple[list[Hypothesis], dict, str]:
    mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
    ctx = context(j, k)
    if extra_signals:  # подмена констант нашла маленький контрпример: это сильнее синтаксических подсказок
        ctx["signals"] = extra_signals + "\n" + ctx["signals"]
    prompt = prompts.ANALYST.format(**ctx, memory=mem, n_hyp=cfg.n_hyp,
                                    reasoning=prompts.REASONING_COT if cfg.cot else prompts.REASONING_NONE)
    msgs = [{"role": "user", "content": prompt}]
    text, usage = llm.ask(msgs, max_tokens=ANALYST_TOKENS, tag=tag)
    hyps = parse_hypotheses(text, with_code=False)[: cfg.n_hyp]
    if (not hyps or not all(complete_hypothesis(h) for h in hyps)) and usage.get("finish") == "length":
        # Частичный структурированный ответ хуже отсутствующего: Writer иначе потратит много токенов на догадку.
        more = ("Предыдущий ответ обрезан или не содержит construction. Без рассуждений верни только полные "
                "блоки (### Гипотеза, class, type, trigger, mechanism, construction, cost); каждый блок обязан "
                "описывать допустимое семейство входов.")
        text2, u2 = llm.ask(msgs + [{"role": "assistant", "content": text}, {"role": "user", "content": more}],
                            max_tokens=SALVAGE_TOKENS, tag=tag + " salvage")
        usage = {**usage, "total_tokens": usage.get("total_tokens", 0) + u2.get("total_tokens", 0), "salvage": True}
        text = text + "\n\n--- дозапрос ---\n" + text2
        repaired_hyps = parse_hypotheses(text2, with_code=False)[: cfg.n_hyp]
        if any(complete_hypothesis(h) for h in repaired_hyps):
            # полные из первого ответа + полные из дозапроса (на финале обрывалась вторая гипотеза TLE)
            keep = [h for h in hyps if complete_hypothesis(h)]
            seen = {h.trigger.strip().lower() for h in keep}
            keep += [h for h in repaired_hyps if complete_hypothesis(h) and h.trigger.strip().lower() not in seen]
            hyps = keep[: cfg.n_hyp]
            for i, h in enumerate(hyps, 1):
                h.idx = i
    if not hyps:
        # При нарушенном формате сохраняем в памяти гипотезу для аварийного поиска.
        hyps = [Hypothesis(1, "logic", "WA", "аварийный поиск малого допустимого контрпримера")]
    return hyps, usage, text
