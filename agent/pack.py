"""Собрать контртесты в zip для тест-системы (файлы в корне архива, без папок).

    python -m agent.pack                      # accepted + candidate + без статуса -> submit.zip
    python -m agent.pack --tasks 6 7 8        # только эти задачи
    python -m agent.pack --accepted-only      # только засчитанные системой
    python -m agent.pack -o part.zip          # другое имя архива

Отвергнутые тесты (rejected в problems/submission.json, файлы .fail / .invalid) не берём никогда.
Засчитанные кладём всегда: если система считает только последнюю посылку, без них баллы пропадут.
Остальные перед упаковкой проверяем validator.py задачи: недопустимый тест не кладём (так в found/ попал
пустой 9-3.in). Сборку архива без CLI использует автоотправка (agent/submit.py).
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

from agent.config import PROBLEMS_DIR, SUBMISSION_ARCHIVE
from agent.services import manifest
from agent.judge import canonical_test, task_validator, validate_input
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


def collect(problems: Path, tasks: list[str] | None = None, accepted_only: bool = False,
            statuses: dict[str, str] | None = None) -> tuple[list[Path], list[str]]:
    """(что кладём в архив, что не кладём и почему). ValueError, если архив собирать нельзя."""
    statuses = manifest.load(problems) if statuses is None else statuses
    files = sorted(all_found(problems), key=lambda f: manifest.key(f.name))
    if tasks:
        files = [f for f in files if f.parent.parent.name in tasks]
    bad = [f for f in files if not manifest.NAME.match(f.name)]
    if bad:
        raise ValueError(f"Неверные имена (нужно N-K.in): {bad}")
    names = [f.name for f in files]
    dups = {n for n in names if names.count(n) > 1}
    if dups:
        raise ValueError(f"Дубликаты: {dups}")
    lost = sorted(n for n, s in statuses.items() if s == "accepted" and n not in names
                  and (not tasks or n.split("-")[0] in tasks))
    if lost:
        raise ValueError(f"Засчитанные тесты пропали из found/: {' '.join(lost)}. Верни файлы (git), иначе посылка без них")
    files, skipped = choose(files, statuses, accepted_only)
    big = [f"{f.name} ({f.stat().st_size} > {lim})" for f in files
           if (lim := input_limit(f.parent.parent)) is not None and f.stat().st_size > lim]
    if big:
        raise ValueError(f"Тесты больше лимита размера входа из условия, система их не примет: {', '.join(big)}")
    keep = []
    for f in files:
        if manifest.status_of(f, statuses) != "accepted":  # засчитанные система уже признала допустимыми
            task = f.parent.parent
            ok, why = validate_input(f.read_bytes().decode("utf-8", "replace"), input_limit(task), task_validator(task))
            if ok is False:
                skipped.append(f"{f.name}=не прошёл validator ({why[:60]})")
                continue
        keep.append(f)
    return keep, skipped


def write_zip(out: Path, files: list[Path]) -> None:
    """В архив идёт канонический текст теста: лишняя пустая строка в конце = «Некорректный тест» (3-4, 3-5)."""
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            raw = f.read_bytes().decode("utf-8", "replace")
            fixed = canonical_test(raw)
            if fixed != raw:
                print(f"{f.name}: убрал пробелы/пустые строки в конце")
            z.writestr(f.name, fixed)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Собрать found/*.in в zip")
    ap.add_argument("out", nargs="?", default=None, help="имя архива (по умолчанию submit.zip)")
    ap.add_argument("-o", "--output", default=None, help="имя архива")
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    ap.add_argument("--problems", type=Path, default=PROBLEMS_DIR, help="папка задач (для финала своя)")
    ap.add_argument("--accepted-only", action="store_true", help="только тесты, засчитанные системой")
    a = ap.parse_args(argv)
    out = Path(a.output or a.out or SUBMISSION_ARCHIVE)

    try:
        statuses = manifest.load(a.problems)
        files, skipped = collect(a.problems, a.tasks, a.accepted_only, statuses)
    except ValueError as e:
        sys.exit(str(e))
    if not files:
        sys.exit("Нечего упаковывать")
    write_zip(out, files)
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
