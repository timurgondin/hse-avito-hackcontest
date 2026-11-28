"""Файлы задачи, примеры из условия и ограничения судьи."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from agent.config import ARTIFACTS_DIR, DEFAULT_ML, DEFAULT_TL, FOUND_DIR, STATEMENT_FILE

LANG = {".py": "python", ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp"}

def source(task: Path, name: str) -> Path:
    """problems/N/N-<name>.(py|cpp)."""
    for f in sorted(task.glob(f"{task.name}-{name}.*")):
        if f.suffix in LANG:
            return f
    raise FileNotFoundError(f"{task}/{task.name}-{name}.*")

def statement(task: Path) -> str:
    return (task / STATEMENT_FILE).read_text(encoding="utf-8").strip()

def code_block(src: Path) -> str:
    return f"```{LANG[src.suffix]}\n{src.read_text(encoding='utf-8').strip()}\n```"

_EXAMPLE = re.compile(
    r"\*\*(?:Ввод|Входные данные|Input)\*\*\s*```[^\n]*\n(.*?)```\s*"
    r"\*\*(?:Вывод|Выходные данные|Output)\*\*\s*```[^\n]*\n(.*?)```",
    re.S,
)

def examples(text: str) -> list[tuple[str, str]]:
    """Пары (ввод, вывод) из примеров условия."""
    return [(i.strip("\n") + "\n", o.strip("\n") + "\n") for i, o in _EXAMPLE.findall(text)]


def task_dirs(root: Path, only: list[str] | None) -> list[Path]:
    ds = [d for d in root.iterdir() if (d / STATEMENT_FILE).exists() and (not only or d.name in only)]
    return sorted(ds, key=lambda d: (not d.name.isdigit(), int(d.name) if d.name.isdigit() else 0, d.name))


def limits(task: Path) -> tuple[float, float]:
    """(TL в секундах, ML в МиБ) из первой строки statement.md."""
    head = (task / STATEMENT_FILE).read_text(encoding="utf-8").split("\n", 1)[0]
    tl = re.search(r"([\d.,]+)\s*секунд", head)
    ml = re.search(r"(\d+)\s*(?:МиБ|МБ|MiB|MB)", head)
    if not tl or not ml:
        print(f"[judge] {task}: не разобрал лимиты в «{head}», беру 2 с / 256 МиБ", file=sys.stderr)
    return (float(tl.group(1).replace(",", ".")) if tl else DEFAULT_TL,
            float(ml.group(1)) if ml else DEFAULT_ML)


# «Размер входа не превышает 1 Мб», «объём входных данных не более 512 килобайт» и т.п.
# Единицы десятичные (1 Мб = 10^6 байт, даже если написано МиБ): так строже, тест точно влезет.
_INPUT_LIMIT = re.compile(
    r"(?:размер|объ[её]м)\s+(?:всего\s+)?(?:входа|ввода|входного\s+файла|входных\s+данных)[^.\n]{0,40}?"
    r"(\d+(?:[.,]\d+)?)\s*(кило|мега|kilo|mega|к|м|k|m)?(?:и?б\b|байт|i?b\b|bytes?)", re.I)


def input_limit(task: Path) -> int | None:
    """Лимит размера входа в байтах из statement.md или None, если в условии его нет."""
    m = _INPUT_LIMIT.search((task / STATEMENT_FILE).read_text(encoding="utf-8"))
    if not m:
        return None
    unit = (m.group(2) or "").lower()
    mult = 10**3 if unit[:1] in ("к", "k") else 10**6 if unit[:1] in ("м", "m") else 1
    return int(float(m.group(1).replace(",", ".")) * mult)


def solution_files(task: Path) -> dict[str, Path]:
    """Источники судьи в порядке имён, с последним совпадением для каждого номера."""
    n = task.name
    sources = {}
    for f in sorted(task.glob(f"{n}-*.*")):
        m = re.fullmatch(rf"{re.escape(n)}-(correct|\d+)\.(py|cpp|cc|cxx)", f.name)
        if m:
            sources[m.group(1)] = f
    return sources


def artifact_path(task: Path, name: str) -> Path:
    return task / ARTIFACTS_DIR / name


def readable_artifact(task: Path, name: str) -> Path:
    """До первой пересборки читает старую раскладку внешних задач."""
    path = artifact_path(task, name)
    return path if path.parent.is_dir() else task / name


def found_dir(task: Path) -> Path:
    return task / FOUND_DIR


def found_test(task: Path, k: str) -> Path:
    return found_dir(task) / f"{task.name}-{k}.in"


def found_tests(task: Path) -> list[Path]:
    return sorted(found_dir(task).glob("*.in"))


def all_found(problems: Path):
    return problems.glob(f"*/{FOUND_DIR}/*.in")
