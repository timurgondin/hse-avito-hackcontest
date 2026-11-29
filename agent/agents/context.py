"""Общие контексты запросов: условие, исходники, сигналы и лимиты."""
from __future__ import annotations

import re

from agent.judge import Judge
from agent.problem import code_block, examples, source, statement
from agent.services.static_signals import static_signals


def _limits(j: Judge) -> str:
    size = (f"точный лимит размера входа: {j.max_input} байт" if j.max_input is not None
            else "точный лимит размера входа в условии не найден")
    return f"CPU TL: {j.tl:g} с; память: {j.ml:g} МиБ; {size}."

def context(j: Judge, k: str) -> dict:
    correct_src = source(j.task, "correct")
    wrong_src = source(j.task, k)
    return {"statement": statement(j.task), "correct": code_block(correct_src), "wrong": code_block(wrong_src),
            "limits": _limits(j), "signals": static_signals(wrong_src, correct_src)}

_EXAMPLE_HEADING = re.compile(r"^#{1,6}\s*(?:пример|examples?|sample)\b.*$", re.I | re.M)

def generator_context(j: Judge) -> dict:
    """Минимальный контекст для Writer-а: ему нужен формат, а не весь исходник решения.

    Разделение анализа и конструирования резко уменьшает расход токенов и не даёт Writer-у заново рассуждать о
    баге вместо печати программы. Примеры условия отрезаем, чтобы генератор не копировал готовый вход, но первый
    вход показываем как образец формата: в задаче 3 финала текст и примеры расходились (root на отдельной строке
    против «N root»), валидатор следовал примерам, и Writer без них получал INVALID на всех тестах.
    """
    full = statement(j.task)
    text = full
    example = _EXAMPLE_HEADING.search(text)
    if example:
        text = text[:example.start()].rstrip()
    sample = examples(full)
    if sample:
        text += ("\n\n## Точный формат входа на примере из условия\n"
                 "Только чтобы видеть расположение чисел по строкам; этот вход как тест не используй.\n"
                 f"```\n{sample[0][0]}```")
    return {"statement": text, "limits": _limits(j)}
