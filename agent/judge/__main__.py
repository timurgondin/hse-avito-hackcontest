"""Команда судьи для проверки файлов, stdin и найденных контртестов."""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

from agent.problem import found_tests
from .core import Judge, Verdict


def _fmt(name: str, v: Verdict, src: str) -> str:
    t = f"cpu {v.cpu:.2f}s" if v.cpu is not None else ""
    r = f"ref {v.ref_cpu:.2f}s" if v.ref_cpu is not None else ""
    mark = "HACK" if v.hack else "    "
    why = " ".join(v.why.split())
    return f"{name:<7} {mark} {v.verdict:<13} {t:<11} {r:<11} {src}  {why}".rstrip()

def main(argv: list[str] | None = None, *, prog=None) -> int:
    ap = argparse.ArgumentParser(prog=prog, description="Судья хак-контеста")
    ap.add_argument("task", type=Path, help="папка задачи, например problems/4")
    ap.add_argument("tests", nargs="*", type=Path, help="файлы тестов; '-' = прочитать тест из stdin")
    ap.add_argument("-k", nargs="+", help="номера неправильных решений (по умолчанию все)")
    ap.add_argument("--save", action="store_true", help="сохранить взломы в found/")
    ap.add_argument("--force", action="store_true", help="перезаписывать found/ при --save")
    ap.add_argument("--found", action="store_true", help="перепроверить все found/N-K.in")
    ap.add_argument("--json", action="store_true", help="вывод JSON-строками")
    a = ap.parse_args(argv)

    j = Judge(a.task)
    jobs: list[tuple[Path, list[str] | None]] = [(t, a.k) for t in a.tests]
    if a.found:
        for f in found_tests(a.task):
            m = re.fullmatch(rf"{re.escape(j.n)}-(\d+)\.in", f.name)
            if m and m.group(1) in j.wrong:
                jobs.append((f, [m.group(1)]))
            else:
                print(f"[judge] лишний файл в found/: {f.name}", file=sys.stderr)
    if not jobs:
        ap.error("нужны тесты или --found")

    n_hacks = n_bad = 0
    for test, ks in jobs:
        inp = sys.stdin.buffer.read().decode() if str(test) == "-" else test.read_bytes().decode()
        for k, v in j.judge(inp, ks).items():
            n_hacks += v.hack
            n_bad += a.found and not v.hack
            saved = j.save(k, inp, a.force) if a.save and v.hack else None
            if a.json:
                print(json.dumps({"task": j.n, "k": k, "test": str(test), **asdict(v),
                                  "saved": str(saved) if saved else None}, ensure_ascii=False))
            else:
                print(_fmt(f"{j.n}-{k}", v, str(test)) + (f"  -> {saved}" if saved else ""))
    if a.found and n_bad:
        print(f"[judge] {n_bad} тест(ов) в found/ больше не ломают решение!", file=sys.stderr)
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main(prog="judge.py"))
