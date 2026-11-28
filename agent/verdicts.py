"""Вердикты тест-системы → лог и found/.

    python -m agent.verdicts ok 1-1 2-2 3-4        # «Удачный взлом»
    python -m agent.verdicts fail 3-3 3-5          # «Неудачный взлом»: тест корректен, но решение его прошло
    python -m agent.verdicts invalid 4-2 7-4       # «Некорректный тест»
    python -m agent.verdicts                       # сводка

fail / invalid: found/N-K.in переименовывается в N-K.in.fail / N-K.in.invalid. Такой файл не попадёт в zip,
а агент при следующем запуске снова атакует пару.
Всё пишется в runs/verdicts.jsonl: это точность нашего судьи относительно системы, данные для экспериментов.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

LOG = Path("runs") / "verdicts.jsonl"
KINDS = ("ok", "fail", "invalid")


def record(kind: str, pairs: list[str], problems: Path = Path("problems")) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        for pair in pairs:
            n, _, k = pair.partition("-")
            test = problems / n / "found" / f"{pair}.in"
            sha = hashlib.sha1(test.read_bytes()).hexdigest()[:12] if test.exists() else None
            if kind != "ok" and test.exists():
                test.rename(test.with_name(f"{test.name}.{kind}"))
                note = f"переименован в {test.name}.{kind}"
            elif kind != "ok":
                note = "файла в found/ нет, только записал вердикт"
            else:
                note = "ок" if test.exists() else "файла в found/ нет, только записал вердикт"
            f.write(json.dumps({"ts": round(time.time()), "pair": pair, "verdict": kind, "test_sha1": sha},
                               ensure_ascii=False) + "\n")
            print(f"{pair}: {kind} ({note})")


def summary() -> None:
    if not LOG.exists():
        print("вердиктов пока нет")
        return
    last: dict[str, str] = {}
    for line in LOG.read_text().splitlines():
        d = json.loads(line)
        last[d["pair"]] = d["verdict"]  # берём последний вердикт по паре
    by = {kind: sorted((p for p, v in last.items() if v == kind),
                       key=lambda s: tuple(int(x) for x in s.split("-"))) for kind in KINDS}
    total = len(last)
    for kind in KINDS:
        print(f"{kind:<8} {len(by[kind]):>3}  {' '.join(by[kind])}")
    if total:
        print(f"Точность локального судьи: {len(by['ok'])}/{total} взломов подтверждены системой")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        summary()
        return 0
    kind, pairs = argv[0], argv[1:]
    if kind not in KINDS or not pairs:
        print(__doc__)
        return 1
    record(kind, pairs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
