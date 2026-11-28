"""Настройки раунда, резервы токенов и лимиты ролей."""
from dataclasses import dataclass

ANALYST_TOKENS = 1400   # только короткие структурированные гипотезы, без длинного CoT
CRITIC_TOKENS = 1200    # дополнительный, выключенный по умолчанию режим проверки
WRITER_TOKENS = 1500    # один компактный генератор за вызов
REPAIR_TOKENS = 1100    # только восстановление исполняемого генератора, без повторного анализа
ONESHOT_TOKENS = 5000
SALVAGE_TOKENS = 650    # дозапрос «только гипотезы», если ответ неполный
# Writer просят генератор не дольше 2 с; 5 с — запас на нагрузку от параллельных задач. Сломанный генератор
# много времени не съест: execute() останавливает гипотезу после первой же ошибки генератора.
GEN_TIMEOUT = 5.0
TLE_CONFIRM_RUNS = 3


# Резерв токенов перед LLM-шагом (вход + выход) с запасом: параллельные задачи не должны вместе перескочить
# часовую квоту, пока ни одна ещё не отчиталась о расходе.
ROUND_TOKEN_RESERVE = 18_000
SPEC_TOKEN_RESERVE = 25_000
DEFAULT_TOTAL_BUDGET = 80_000


@dataclass
class Config:
    cot: bool = True
    experts: bool = True
    oneshot: bool = False
    n_hyp: int = 2
    max_tests: int = 200
    time_budget: float = 30.0
    workers: int = 4
    save: bool = True
    force_save: bool = False
    cross: bool = True
    critic: bool = False
    repair: bool = True
    repair_limit: int = 1  # не больше одного дополнительного LLM-вызова на раунд
