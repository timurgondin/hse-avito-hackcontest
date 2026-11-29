"""Вердикты тест-системы → problems/submission.json, found/ и лог runs/verdicts.jsonl.

    python -m agent.verdicts ok 1-1 2-2 3-4        # «Удачный взлом»     → accepted
    python -m agent.verdicts fail 3-3 3-5          # «Неудачный взлом»   → rejected, found/N-K.in → N-K.in.fail
    python -m agent.verdicts invalid 4-2 7-4       # «Некорректный тест» → rejected, found/N-K.in → N-K.in.invalid
    python -m agent.verdicts                       # сводка
    python -m agent.verdicts --problems problems2 fail 1-2   # задачи финала: свой submission.json и found/

Отвергнутый тест не попадёт в zip, а агент при следующем запуске атакует пару заново с чистой памятью.
runs/verdicts.jsonl — точность нашего судьи относительно системы, данные для экспериментов.
"""
from __future__ import annotations

import hashlib
import sys
import time
from pathlib import Path

from agent.config import PROBLEMS_DIR, VERDICTS_LOG
from agent.logger import console, write_jsonl
from agent.problem import found_dir
from agent.services import manifest

LOG = VERDICTS_LOG
KINDS = {"ok": "accepted", "fail": "rejected", "invalid": "rejected"}


def record(kind: str, pairs: list[str], problems: Path = PROBLEMS_DIR) -> None:
    tests = manifest.load(problems)
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        for pair in pairs:
            n, _, _k = pair.partition("-")
            test = found_dir(problems / n) / f"{pair}.in"
            sha = hashlib.sha1(test.read_bytes()).hexdigest()[:12] if test.exists() else None
            if kind != "ok" and test.exists():
                test.rename(test.with_name(f"{test.name}.{kind}"))
                note = f"found/{test.name} → {test.name}.{kind}"
            elif not test.exists():
                note = "файла в found/ нет, записал только вердикт"
            else:
                note = "ок"
            tests[f"{pair}.in"] = KINDS[kind]
            write_jsonl(f, {"pair": pair, "verdict": kind, "test_sha1": sha}, ts=round(time.time()))
            console(f"{pair}: {kind} → {KINDS[kind]} ({note})")
    manifest.save(tests, problems)


def summary(problems: Path = PROBLEMS_DIR) -> None:
    tests = manifest.load(problems)
    key = lambda s: tuple(int(x) for x in s.split("-"))  # noqa: E731
    for status in manifest.STATUSES:
        pairs = sorted((n[:-3] for n, s in tests.items() if s == status), key=key)
        console(f"{status:<10} {len(pairs):>3}  {' '.join(pairs)}")
    judged = [s for s in tests.values() if s != "candidate"]
    if judged:
        console(f"Точность нашего судьи: система засчитала {judged.count('accepted')} из {len(judged)} сданных взломов")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    problems = PROBLEMS_DIR
    if argv[:1] == ["--problems"]:
        if len(argv) < 2:
            console(__doc__)
            return 1
        problems, argv = Path(argv[1]), argv[2:]
    try:
        if not argv:
            summary(problems)
            return 0
        kind, pairs = argv[0], argv[1:]
        if kind not in KINDS or not pairs or any(len(p.split("-")) != 2 for p in pairs):
            console(__doc__)
            return 1
        record(kind, pairs, problems)
    except ValueError as e:  # битый problems/submission.json
        sys.exit(str(e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
