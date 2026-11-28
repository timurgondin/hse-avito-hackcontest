"""Выбор параметров прогона и учёт токенного бюджета."""
from __future__ import annotations

from agent.config import Config


def route(cls: str, cfg: Config) -> dict:
    """Роутер: параметры прогона по классу гипотезы."""
    if cls == "tle":
        # У TLE допустим единственный детерминированный worst-case, но оставляем несколько seed для
        # генераторов, которые строят близкие максимальные варианты. Подтверждение времени отдельно.
        return {"max_tests": 5, "workers": 1, "time_budget": cfg.time_budget * 2}
    if cls in ("logic", "hash"):  # генератор сам ищет контрпример, каждый seed дорогой
        return {"max_tests": min(40, cfg.max_tests), "workers": cfg.workers, "time_budget": cfg.time_budget * 1.5}
    return {"max_tests": cfg.max_tests, "workers": cfg.workers, "time_budget": cfg.time_budget}
