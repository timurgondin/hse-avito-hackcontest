"""Загрузка точного текста промптов и подсказок Writer."""
from pathlib import Path

_DIRECTORY = Path(__file__).parent
CLASSES = ("edge", "tle", "overflow", "precision", "hash", "logic", "re")


def load(name: str) -> str:
    """Сохраняет пробелы и переводы строк шаблона."""
    return (_DIRECTORY / f"{name}.md").read_bytes().decode("utf-8")


SPEC = load("spec")
SPEC_REPAIR = load("spec_repair")
ANALYST = load("analyst")
MEMORY = load("memory")
REASONING_COT = load("reasoning_cot")
REASONING_NONE = load("reasoning_none")
WRITER = load("writer")
HYPOTHESIS_CRITIC = load("critic")
GENERATOR_REPAIR = load("generator_repair")
CHECKER_REPAIR = load("checker_repair")
ONESHOT = load("oneshot")

GENERATOR_ADVICE = {key: load(f"advice/{key}") for key in ("tle", "logic", "hash", "re")}
