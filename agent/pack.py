"""Собрать контртесты в zip для тест-системы (файлы в корне архива, без папок).

    python -m agent.pack                      # accepted + candidate + без статуса -> submit.zip
    python -m agent.pack --tasks 6 7 8        # только эти задачи
    python -m agent.pack --accepted-only      # только засчитанные системой
    python -m agent.pack -o part.zip          # другое имя архива

Отвергнутые тесты (rejected в problems/submission.json, файлы .fail / .invalid) не берём никогда.
Засчитанные кладём всегда: если система считает только последнюю посылку, без них баллы пропадут.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

from agent.config import PROBLEMS_DIR, SUBMISSION_ARCHIVE
from agent.services import manifest
from agent.problem import all_found, input_limit


def choose(files: list[Path], statuses: dict[str, str], accepted_only: bool) -> tuple[list[Path], list[str]]:
    """(что кладём, почему остальное не кладём)."""
    keep, skipped = [], []
    for f in files:
        st = manifest.status_of(f, statuses) or "без статуса"
        if st == "rejected" or (accepted_only and st != "accepted"):
            skipped.append(f"{f.name}={st}")
        else:
            keep.append(f)
    return keep, skipped


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Собрать found/*.in в zip")
    ap.add_argument("out", nargs="?", default=None, help="имя архива (по умолчанию submit.zip)")
    ap.add_argument("-o", "--output", default=None, help="имя архива")
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    ap.add_argument("--accepted-only", action="store_true", help="только тесты, засчитанные системой")
    a = ap.parse_args(argv)
    out = Path(a.output or a.out or SUBMISSION_ARCHIVE)

    try:
        statuses = manifest.load()
    except ValueError as e:
        sys.exit(str(e))
    files = sorted(all_found(PROBLEMS_DIR), key=lambda f: manifest.key(f.name))
    if a.tasks:
        files = [f for f in files if f.parent.parent.name in a.tasks]
    bad = [f for f in files if not manifest.NAME.match(f.name)]
    if bad:
        sys.exit(f"Неверные имена (нужно N-K.in): {bad}")
    names = [f.name for f in files]
    dups = {n for n in names if names.count(n) > 1}
    if dups:
        sys.exit(f"Дубликаты: {dups}")
    lost = sorted(n for n, s in statuses.items() if s == "accepted" and n not in names
                  and (not a.tasks or n.split("-")[0] in a.tasks))
    if lost:
        sys.exit(f"Засчитанные тесты пропали из found/: {' '.join(lost)}. Верни файлы (git), иначе посылка без них")
    files, skipped = choose(files, statuses, a.accepted_only)
    if not files:
        sys.exit("Нечего упаковывать")
    big = [f"{f.name} ({f.stat().st_size} > {lim})" for f in files
           if (lim := input_limit(f.parent.parent)) is not None and f.stat().st_size > lim]
    if big:
        sys.exit(f"Тесты больше лимита размера входа из условия, система их не примет: {', '.join(big)}")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arcname=f.name)
    by = {}
    for f in files:
        by.setdefault(manifest.status_of(f, statuses) or "без статуса", []).append(f.name[:-3])
    print(f"{out}: {len(files)} тест(ов). " + "; ".join(
        f"{st} {len(v)}: {' '.join(v)}" for st, v in sorted(by.items())))
    if skipped:
        print(f"Не включены: {' '.join(skipped)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
