"""Выбор параметров прогона и учёт токенного бюджета."""
from __future__ import annotations

import threading

from agent.config import SEARCH_MAX_TESTS, SEARCH_TIME_FACTOR, TLE_MAX_TESTS, TLE_TIME_FACTOR, TLE_WORKERS, Config


def route(cls: str, cfg: Config) -> dict:
    """Роутер: параметры прогона по классу гипотезы."""
    if cls == "tle":
        # У TLE допустим единственный детерминированный worst-case, но оставляем несколько seed для
        # генераторов, которые строят близкие максимальные варианты. Подтверждение времени отдельно.
        return {"max_tests": TLE_MAX_TESTS, "workers": TLE_WORKERS, "time_budget": cfg.time_budget * TLE_TIME_FACTOR}
    if cls in ("logic", "hash"):  # генератор сам ищет контрпример, каждый seed дорогой
        return {"max_tests": min(SEARCH_MAX_TESTS, cfg.max_tests), "workers": cfg.workers,
                "time_budget": cfg.time_budget * SEARCH_TIME_FACTOR}
    return {"max_tests": cfg.max_tests, "workers": cfg.workers, "time_budget": cfg.time_budget}


class TokenBudget:
    """Общий токенный бюджет запуска и резервы под LLM-шаги параллельных задач.

    Резерв берётся с запасом до начала шага, а после шага заменяется фактическим расходом. Если места нет, но
    резерв держат другие шаги, ждём их отчёта: обычно они тратят меньше резерва, и место освобождается. Отказ
    только тогда, когда чужих резервов нет, а бюджета всё равно не хватает. Шаг держит не больше одного резерва
    и сам никогда не ждёт, поэтому ожидание не может зациклиться.
    """

    def __init__(self, limit: int):
        self.limit = limit
        self.total_tokens = 0
        self.reserved_tokens = 0
        self.token_lock = threading.Condition()

    def reserve(self, amount: int) -> bool:
        """Резервирует токены под LLM-шаг; False, если общий бюджет запуска кончился."""
        if not self.limit:
            return True
        with self.token_lock:
            while self.total_tokens + self.reserved_tokens + amount > self.limit:
                if not self.reserved_tokens:
                    return False
                self.token_lock.wait()
            self.reserved_tokens += amount
            return True

    def settle(self, reserved: int, used: int) -> None:
        with self.token_lock:
            self.reserved_tokens -= reserved
            self.total_tokens += used
            self.token_lock.notify_all()
