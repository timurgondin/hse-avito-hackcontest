"""Собрать найденные контртесты в zip для тест-системы.

Берёт problems/*/found/*.in (имена вида <задача>-<решение>.in) и кладёт в корень архива.
Запуск:
    python -m agent.pack                      # все задачи -> submit.zip
    python -m agent.pack --tasks 6 7 8 9 10   # только эти задачи
    python -m agent.pack -o part.zip          # другое имя архива
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

NAME_RE = re.compile(r"^\d+-\d+\.in$")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Собрать found/*.in в zip")
    ap.add_argument("out", nargs="?", default=None, help="имя архива (по умолчанию submit.zip)")
    ap.add_argument("-o", "--output", default=None, help="имя архива")
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    a = ap.parse_args(argv)
    out = Path(a.output or a.out or "submit.zip")

    files = sorted(Path("problems").glob("*/found/*.in"))
    if a.tasks:
        files = [f for f in files if f.parent.parent.name in a.tasks]
    bad = [f for f in files if not NAME_RE.match(f.name)]
    if bad:
        sys.exit(f"Неверные имена (нужно N-K.in): {bad}")
    names = [f.name for f in files]
    dups = {n for n in names if names.count(n) > 1}
    if dups:
        sys.exit(f"Дубликаты: {dups}")
    if not files:
        sys.exit("Нечего упаковывать: в found/ выбранных задач нет тестов")
    from agent.judge import input_limit
    big = [f"{f.name} ({f.stat().st_size} > {lim})" for f in files
           if (lim := input_limit(f.parent.parent)) is not None and f.stat().st_size > lim]
    if big:
        sys.exit(f"Тесты больше лимита размера входа из условия, система их не примет: {', '.join(big)}")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arcname=f.name)  # без папок — так требует система
    print(f"{out}: {len(files)} тест(ов): {' '.join(names)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
