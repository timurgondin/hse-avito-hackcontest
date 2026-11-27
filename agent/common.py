"""Общие функции: файлы задачи, примеры из условия, разбор ответов модели."""
from __future__ import annotations

import re
from pathlib import Path

LANG = {".py": "python", ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp"}


def source(task: Path, name: str) -> Path:
    """problems/N/N-<name>.(py|cpp)."""
    for f in sorted(task.glob(f"{task.name}-{name}.*")):
        if f.suffix in LANG:
            return f
    raise FileNotFoundError(f"{task}/{task.name}-{name}.*")


def statement(task: Path) -> str:
    return (task / "statement.md").read_text(encoding="utf-8").strip()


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


def fenced(text: str) -> list[tuple[str, str]]:
    """Все блоки ``` в ответе модели: [(info-строка, код)]. Незакрытый последний блок тоже берём (ответ обрезан)."""
    blocks = re.findall(r"```([^\n`]*)\n(.*?)```", text, re.S)
    tail = re.search(r"```([^\n`]*)\n((?:(?!```).)*)$", text, re.S)
    if tail and text.count("```") % 2 == 1:
        blocks.append((tail.group(1), tail.group(2)))
    return [(info.strip().lower(), code) for info, code in blocks]
