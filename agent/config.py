"""Дефолты CLI, настройки ролей, исполнения, окружения и путей."""
import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

ANALYST_TOKENS = 2600   # короткие структурированные гипотезы без длинного CoT; при 1400 вторая гипотеза часто обрывалась без construction/cost
CRITIC_TOKENS = 1200    # дополнительный, выключенный по умолчанию режим проверки
WRITER_TOKENS = 2500    # один генератор; при 1500 модель рассуждала в комментариях и обрезалась (12 раз за финал)
REPAIR_TOKENS = 2000    # только восстановление исполняемого генератора, без повторного анализа
REPAIR_VALIDATOR_CHARS = 4000  # validator.py в промпте ремонта, если тесты были недопустимы
INVALID_SAMPLE_CHARS = 300
ONESHOT_TOKENS = 5000
SALVAGE_TOKENS = 1200   # дозапрос «только гипотезы», если ответ неполный
# Writer просят генератор не дольше 2 с; 5 с — запас на нагрузку от параллельных задач. Сломанный генератор
# много времени не съест: execute() останавливает гипотезу после первой же ошибки генератора.
GEN_TIMEOUT = 5.0
TLE_CONFIRM_RUNS = 3

# Мутации (без LLM): каждый тест генератора даёт MUTATIONS_PER_BASE мутантов. Мутация меняет 1–3 числа теста:
# делает равным другому числу теста, сдвигает на ±1, ставит 0/1/2 или меняет два числа местами. Допустимость
# мутанта проверяет validator.py, поэтому сами мутации ничего не знают о задаче.
DEFAULT_MUTATE_TIME = 60.0   # секунд на задачу после стресса
MUTATE_TESTS = 3000
MUTATIONS_PER_BASE = 10
MUTATE_ROUND_TIME = 20.0     # секунд мутаций вокруг генератора гипотезы, которая не взломала цель
MUTATE_BASE_TIMEOUT = 4      # базовый генератор внутри обёртки; на всю обёртку действует GEN_TIMEOUT


# Резерв токенов перед LLM-шагом (вход + выход) с запасом: параллельные задачи не должны вместе перескочить
# часовую квоту, пока ни одна ещё не отчиталась о расходе.
ROUND_TOKEN_RESERVE = 18_000
SPEC_TOKEN_RESERVE = 25_000
DEFAULT_TOTAL_BUDGET = 500_000   # финал: 435k за 20 мин без отказов квоты


# Артефакты и логи.
PROBLEMS_DIR = Path("problems")
RUNS_DIR = Path("runs")
MEMORY_DIR = RUNS_DIR / "memory"
VERDICTS_LOG = RUNS_DIR / "verdicts.jsonl"
RUN_LOG = "log.jsonl"
SUBMISSION_FILE = "submission.json"
SUBMISSION_ARCHIVE = "submit.zip"
STATEMENT_FILE = "statement.md"
FOUND_DIR = "found"
ARTIFACTS_DIR = "artifacts"
VALIDATOR_FILE = "validator.py"
GENERATOR_FILE = "gen.py"
CHECKER_FILE = "checker.py"
SPEC_FILE = "spec.json"

# Значения CLI и настройки раунда.
DEFAULT_ROUNDS = 3
DEFAULT_HYPOTHESES = 2
DEFAULT_TESTS = 200
DEFAULT_TEST_TIME = 30.0
DEFAULT_STRESS_TESTS = 3000
DEFAULT_STRESS_TIME = 60.0
DEFAULT_TASK_BUDGET = 0         # без лимита на задачу: раунды идут вширь, общий бюджет делит сам
DEFAULT_PARALLEL = 5            # задачи параллельно: раунд почти целиком ждёт ответов LLM
# Закрытый тест: все задачи не дольше 30 минут. После DEADLINE новые раунды не начинаются; идущий раунд
# доигрывает гипотезы до DEADLINE + ROUND_GRACE, дальше пропускает их (финал: раунд пары до 3.6 мин).
DEFAULT_DEADLINE_MIN = 22.0
ROUND_GRACE_MIN = 3.0
DEFAULT_WORKERS = 0
DEFAULT_CONFIG_WORKERS = 4
DEFAULT_REPAIR_LIMIT = 1
MIN_TEST_WORKERS = 2
FALLBACK_CPU_COUNT = 4

# Модель и параметры запросов.
LLM_MODEL = "Qwen/Qwen3-Coder-Next"
LLM_DEFAULT_URL = "https://hack-contest.hse-hack-club.ru/v1"
LLM_TIMEOUT = 300
LLM_RETRIES = 4
LLM_MAX_TOKENS = 2048
LLM_TEMPERATURE = 0.2
LLM_SMOKE_TOKENS = 64
BASELINE_WORKERS = 4
BASELINE_MAX_TOKENS = 4096
GENERATOR_TEMPERATURE = 0
SPEC_MAX_REPAIRS = 3       # задача 3 финала: валидатор трижды проверял свойство из вопроса задачи и был выброшен
SPEC_TOKENS = 6000
SPEC_GEN_SEEDS = 30
SPEC_MIN_UNIQUE_SHARE = 2 / 3   # разных тестов среди годных seed
# Сколько seed из SPEC_GEN_SEEDS генератору можно провалить (упал, пустой вывод, тест не прошёл валидатор или
# уронил эталон). Плохие seed стресс и так отсеет валидатором, а без генератора задача теряет стресс и мутации:
# на финале так остались без генератора задачи 1, 3, 4 (4+ плохих seed из 30 при допуске 3). Теперь генератор
# годен, если хотя бы треть seed даёт годный тест; остальное уходит модели как замечание.
SPEC_GEN_MAX_BAD = SPEC_GEN_SEEDS * 2 // 3
SPEC_GEN_MIN_GOOD = SPEC_GEN_SEEDS // 3
SPEC_GEN_FIRST_FAIL = 6         # первые 6 seed все плохие: генератор сломан, дальше не гоняем
SPEC_GEN_MAX_MEDIAN_BYTES = 2000  # медиана размера теста генератора; больше = замечание «тесты крупные»
SPEC_PADDED_BYTES = 2_000_000   # пример + столько пробелов: ловит выдуманный валидатором лимит размера входа
SPEC_CHECK_TIMEOUT = 10
# Ремонт checker'а во время прогона: если checker отверг вывод эталона, WA задачи не засчитываются. На финале так
# пропали WA по 4-1 и 4-2 (checker задачи 4 требовал пересечения блоков по объёму вместо касания).
CHECKER_FAILURES_KEPT = 5
CHECKER_MAX_REPAIRS = 2       # попыток ремонта на задачу за запуск
CHECKER_REPAIR_TOKENS = 3000
CHECKER_REPAIR_RESERVE = 12_000

# Подмена констант (services/shrink.py): константа неправильного решения, которой нет в эталоне, заменяется маленьким
# числом, и генератор задачи ищет тест, где вариант расходится с эталоном. Один раз на пару, перед первым раундом.
SHRINK_VALUES = (2, 3, 5)
SHRINK_SEEDS = 150
SHRINK_TIME = 15.0

# Маршрутизация и досрочное завершение гипотезы.
TLE_MAX_TESTS = 5
TLE_WORKERS = 1
TLE_TIME_FACTOR = 2
SEARCH_MAX_TESTS = 200   # генераторы гипотез теперь случайно ищут по семейству маленьких входов
SEARCH_TIME_FACTOR = 1.5
INVALID_STOP_TESTS = 20
SINGLE_TEST_DUP_LIMIT = 3
DUP_STOP_COUNT = 20
DUP_TEST_RATIO = 3
FIRST_BATCH_SIZE = 3
BATCHES_PER_WORKER = 2
MEMORY_LOW_TEST_COUNT = 2

# Судья и мониторинг процесса.
DEFAULT_TL = 2.0
DEFAULT_ML = 256.0
CXX_COMPAT = ["-Wno-c++11-narrowing"]
# Как в тест-системе: g++ -std=c++17 -O2 -pipe -fmax-errors=3 (последний флаг влияет только на вывод ошибок,
# а clang на macOS его не знает, поэтому не передаём).
CXXFLAGS = ["-std=c++17", "-O2", "-pipe"]
WRONG_TL = 1.5          # запас по времени стены для неверного решения
CORRECT_TL = 3.0        # запас для эталона, который всё равно обязан уложиться в TL
TLE_REF_MAX = 0.5       # для TLE нужен быстрый эталон
JUDGE_TLE_REPEATS = 3   # число повторов после первого TLE внутри судьи
VALIDATOR_TIMEOUT = 10.0
OUT_LIMIT = 64 * 2**20
POLL_START_DELAY = 0.0005
POLL_MAX_DELAY = 0.005


@dataclass
class Config:
    cot: bool = True
    experts: bool = True
    oneshot: bool = False
    n_hyp: int = DEFAULT_HYPOTHESES
    max_tests: int = DEFAULT_TESTS
    time_budget: float = DEFAULT_TEST_TIME
    workers: int = DEFAULT_CONFIG_WORKERS
    save: bool = True
    force_save: bool = False
    cross: bool = True
    critic: bool = False
    repair: bool = True
    repair_limit: int = DEFAULT_REPAIR_LIMIT  # не больше одного дополнительного LLM-вызова на раунд
    mutate: bool = True
    mutate_time: float = MUTATE_ROUND_TIME
    shrink: bool = True     # подмена констант перед первым раундом пары (services/shrink.py)
    hard_stop: float = 0.0  # time.time(), после которого раунд не начинает новые гипотезы (0 = нет)


def default_cxx() -> str:
    """CXX из окружения, иначе GCC 13, если он есть.

    Под GCC 15+ libstdc++ не собирает код, который зовёт std::__bit_width от знакового типа (так делает 5-5),
    а тест-система, судя по всему, на более старом GCC. На маке g++ это clang, поэтому там ищем любой
    версионный gcc из Homebrew."""
    if os.environ.get("CXX"):
        return os.environ["CXX"]
    for v in (13, 12, 14, 11):
        if shutil.which(f"g++-{v}"):
            return f"g++-{v}"
    if sys.platform == "darwin":
        for v in range(20, 9, -1):
            if shutil.which(f"g++-{v}"):
                return f"g++-{v}"
    return "g++"

def default_python() -> str:
    """JUDGE_PYTHON из окружения; иначе текущий интерпретатор, если он не старше 3.11, иначе python3.11.

    С Python 3.11 int() от строки длиннее 4300 цифр падает, как, вероятно, и в тест-системе (эталон задачи 9
    вызывает sys.set_int_max_str_digits). Под 3.9 такой RE не воспроизвести."""
    if os.environ.get("JUDGE_PYTHON"):
        return os.environ["JUDGE_PYTHON"]
    if hasattr(sys, "set_int_max_str_digits"):
        return sys.executable
    return shutil.which("python3.11") or sys.executable


def llm_settings() -> tuple[str, Path]:
    """Читается при загрузке клиента после dotenv."""
    return (os.environ.get("LLM_BASE_URL", LLM_DEFAULT_URL),
            Path(os.environ.get("LLM_LOG", RUNS_DIR / "llm_calls.jsonl")))


def team_api_key() -> str | None:
    return os.environ.get("TEAM_API_KEY")


SUBMIT_INTERVAL = 30.0      # секунд между посылками команды (правило тест-системы)
SUBMIT_TIMEOUT = 120


def memory_dir(problems: Path) -> Path:
    """Память раундов и seed отдельно для каждой папки задач: номера задач финала могут совпасть с онлайн-этапом."""
    if problems.resolve() == PROBLEMS_DIR.resolve():
        return MEMORY_DIR
    return RUNS_DIR / f"memory-{problems.resolve().name}"


def submit_command() -> str | None:
    """SUBMIT_CMD: команда отправки архива с подстановкой {zip}, например «python client.py submit {zip}».

    Точный интерфейс client.py организаторы показывают в кабинете во время соревнования."""
    return os.environ.get("SUBMIT_CMD")


def judge_build_dir() -> Path:
    return Path(os.environ.get("JUDGE_BUILD", "build"))


def judge_tle_margin() -> float:
    """Запас над TL для различения TLE и колебаний нагрузки."""
    return float(os.environ.get("JUDGE_TLE_MARGIN", "1.05"))
