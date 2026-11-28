"""problems/submission.json — статус каждого нашего теста в тест-системе. Единственный источник правды.

    accepted   система засчитала («Удачный взлом»): пара закрыта, тест не трогаем
    candidate  наш взлом, проверен судьёй, вердикта системы ещё нет
    rejected   система отвергла («Неудачный взлом» / «Некорректный тест»), файл переименован в .fail / .invalid

Нет записи — тест не сдавали. candidate пишет run.py, вердикты системы — verdicts.py, читают run.py и pack.py.
"""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from agent.config import PROBLEMS_DIR, SUBMISSION_FILE

VERSION = 1
STATUSES = ("accepted", "candidate", "rejected")
NAME = re.compile(r"^\d+-\d+\.in$")


def path(problems: Path = PROBLEMS_DIR) -> Path:
    return problems / SUBMISSION_FILE


def key(name: str) -> tuple[int, ...]:
    """«10-2.in» → (10, 2): сортировка по номерам, а не по строке."""
    return tuple(int(x) for x in name[: -len(".in")].split("-"))


def load(problems: Path = PROBLEMS_DIR) -> dict[str, str]:
    """{"3-4.in": "accepted", ...}; пустой словарь, если файла нет."""
    p = path(problems)
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"не читается {p}: {e}") from e
    tests = data.get("tests")
    if data.get("version") != VERSION or not isinstance(tests, dict):
        raise ValueError(f"{p}: ожидается {{'version': {VERSION}, 'tests': {{...}}}}")
    bad = [f"{n}={s}" for n, s in tests.items() if not NAME.fullmatch(n) or s not in STATUSES]
    if bad:
        raise ValueError(f"{p}: неверные записи {' '.join(bad[:5])} (имя N-K.in, статус из {', '.join(STATUSES)})")
    return dict(tests)


def status_of(f: Path, tests: dict[str, str]) -> str:
    """Статус файла found/N-K.in ("" — нет записи). rejected относится к старому тесту: verdicts.py переименовал его
    в .fail / .invalid. Новый файл на том же месте, не совпадающий с отвергнутым, — это candidate."""
    st = tests.get(f.name, "")
    if st == "rejected" and f.exists():
        data = f.read_bytes()
        if not any(g.exists() and g.read_bytes() == data for g in (f.with_name(f.name + ".fail"),
                                                                     f.with_name(f.name + ".invalid"))):
            return "candidate"
    return st


def save(tests: dict[str, str], problems: Path = PROBLEMS_DIR) -> None:
    ordered = {n: tests[n] for n in sorted(tests, key=key)}
    path(problems).write_text(json.dumps({"version": VERSION, "tests": ordered}, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")


class CandidateManifest:
    """Записывает проверенные агентом тесты, сохраняя статусы системы."""

    def __init__(self, problems: Path):
        self.problems = problems
        self.tests = load(problems)
        self.lock = threading.Lock()

    def record_candidate(self, n: str, k: str, saved: str | None) -> None:
        """Новый локальный взлом → candidate (accepted не понижаем)."""
        if not saved:
            return
        name = f"{n}-{k}.in"
        with self.lock:
            if self.tests.get(name) == "accepted":
                return
            self.tests[name] = "candidate"
            save(self.tests, self.problems)

    def record_hacks(self, n: str, hacked: dict) -> None:
        for k, details in hacked.items():
            self.record_candidate(n, k, details.get("saved"))
