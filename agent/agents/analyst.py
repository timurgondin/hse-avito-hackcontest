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

def format_memory(results: list[dict], tl: float) -> str:
    lines = []
    for r in results:
        head = f"- [{r['cls']}/{r['type']}] {r['trigger'] or 'без описания'}"
        details = []
        if r.get("mechanism"):
            details.append(f"механизм: {r['mechanism']}")
        if r.get("construction"):
            details.append(f"конструкция: {r['construction']}")
        if r.get("analysis_error"):
            lines.append(f"{head} → аналитик не дал пригодной конструкции: {r['analysis_error']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: выведи другую полную конструкцию, а не генератор.")
        elif r["gen_errors"] and not r["tests"] and r.get("gen_error", "").startswith("INPUT_LIMIT:"):
            lines.append(f"{head} → construction превысила точный лимит размера входа: {r['gen_error']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: замени construction на совместимое с байтовым лимитом семейство, "
                         "а не пытайся напечатать прежний большой вход."
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["gen_errors"] and not r["tests"]:
            lines.append(f"{head} → генератор падает: {r['gen_error']}. Гипотеза НЕ ПРОВЕРЕНА: "
                         "исправь генератор и проверь ту же причину"
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["tests"] and r["verdicts"].get("INVALID", 0) == r["tests"]:
            lines.append(f"{head} → все тесты нарушают ограничения: {r['invalid_why']}. Гипотеза НЕ ПРОВЕРЕНА: "
                         "построй допустимый тест для той же причины"
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["bad_why"] and r["verdicts"].get("BAD_TEST", 0) * 2 >= r["tests"]:
            lines.append(f"{head} → правильное решение падает на этих тестах, значит они нарушают условие: "
                         f"{r['bad_why']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: исправь вход"
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["verdicts"].get("CHECKER_ERROR", 0):
            lines.append(f"{head} → checker дал ошибку на {r['verdicts']['CHECKER_ERROR']} тестах; "
                         "WA здесь пока недостоверен, ищи только RE/TLE или другой класс ошибки")
        else:
            v = ", ".join(f"{k} {c}" for k, c in r["verdicts"].items())
            msg = f"{head} → {r['tests']} тестов, вердикты [{v}]"
            if r["tests"] <= MEMORY_LOW_TEST_COUNT and r.get("dups", 0) >= SINGLE_TEST_DUP_LIMIT:
                msg += " (генератор печатал один и тот же тест при любом seed, гипотеза толком не проверена)"
            if r["type"] == "TLE" or r["cls"] == "tle":
                msg += (f"; максимум времени неправильного {r['max_cpu']:.2f} с "
                        f"(правильное {r['ref_cpu_at_max']:.2f} с) при TL {tl} с, "
                        f"размер {r.get('best_input_bytes', 0)} байт")
                if r.get("tle_checks"):
                    msg += (f"; подтверждённых TLE-серий: {r.get('tle_confirmed', 0)}, "
                            f"проверочных запусков: {r['tle_checks']}")
                if r.get("needs_repair"):
                    msg += f"; НУЖНО МАСШТАБИРОВАТЬ ТУ ЖЕ КОНСТРУКЦИЮ: {r.get('repair_reason', '')}"
            if r["sample_ok"]:
                msg += f"; пример теста, где ответы совпали: {' / '.join(r['sample_ok'].strip().splitlines())[:200]}"
            if details:
                msg += f"; {'; '.join(details)}"
            lines.append(msg)
    return "\n".join(lines)

def complete_hypothesis(h: Hypothesis) -> bool:
    """Нельзя тратить Writer-вызов на ответ аналитика без конструкции входа."""
    required = (h.trigger, h.mechanism, h.construction)
    if not all(x and not x.lower().startswith("не указан") for x in required):
        return False
    return h.type != "TLE" or bool(h.cost and not h.cost.lower().startswith("не указан"))

def analyst(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
    prompt = prompts.ANALYST.format(**context(j, k), memory=mem, n_hyp=cfg.n_hyp,
                                    reasoning=prompts.REASONING_COT if cfg.cot else prompts.REASONING_NONE)
    msgs = [{"role": "user", "content": prompt}]
    text, usage = llm.ask(msgs, max_tokens=ANALYST_TOKENS, tag=tag)
    hyps = parse_hypotheses(text, with_code=False)[: cfg.n_hyp]
    if (not hyps or not any(complete_hypothesis(h) for h in hyps)) and usage.get("finish") == "length":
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
            hyps = repaired_hyps
    if not hyps:
        # При нарушенном формате сохраняем в памяти гипотезу для аварийного поиска.
        hyps = [Hypothesis(1, "logic", "WA", "аварийный поиск малого допустимого контрпримера")]
    return hyps, usage, text
