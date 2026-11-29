"""Автоотправка контртестов в тест-систему через client.py организаторов.

    SUBMIT_CMD='python client.py submit {zip}' python -m agent.submit   # собрать новое и отправить один раз
    SUBMIT_CMD='...' python -m agent --submit                           # отправлять после фазы 0 и каждого раунда

Протокол системы здесь не зашит: команду client.py организаторы показывают в кабинете во время соревнования,
поэтому она приходит из переменной SUBMIT_CMD с подстановкой {zip}. Отправляем только тесты, которые система
ещё не засчитала и которые в этом процессе ещё не уходили в том же виде. Между посылками держим 30 секунд.
"""
from __future__ import annotations

import argparse
import hashlib
import shlex
import subprocess
import sys
import time
from pathlib import Path

from agent.config import PROBLEMS_DIR, RUNS_DIR, SUBMIT_INTERVAL, SUBMIT_TIMEOUT, submit_command
from agent.logger import console
from agent.pack import collect, write_zip
from agent.services import manifest


class Submitter:
    def __init__(self, command: str, problems: Path, workdir: Path, log=console, tasks: list[str] | None = None):
        self.command, self.problems, self.workdir, self.log, self.tasks = command, problems, workdir, log, tasks
        self.sent: dict[str, str] = {}  # имя теста -> sha1 отправленного содержимого
        self.count = 0
        self.last = 0.0

    def submit(self, label: str) -> dict | None:
        """Собирает и отправляет новые тесты. None, если отправлять нечего."""
        statuses = manifest.load(self.problems)
        files, _ = collect(self.problems, self.tasks, statuses=statuses)
        digest = {f.name: hashlib.sha1(f.read_bytes()).hexdigest() for f in files}
        new = [f for f in files if manifest.status_of(f, statuses) != "accepted" and self.sent.get(f.name) != digest[f.name]]
        if not new:
            return None
        self.count += 1
        self.workdir.mkdir(parents=True, exist_ok=True)
        archive = self.workdir / f"submit-{self.count}.zip"
        write_zip(archive, new)
        wait = SUBMIT_INTERVAL - (time.time() - self.last)
        if self.last and wait > 0:
            time.sleep(wait)
        try:
            # {zip} подставляем после разбиения: путь с пробелами остаётся одним аргументом
            cmd = [part.replace("{zip}", str(archive.resolve())) for part in shlex.split(self.command)]
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=SUBMIT_TIMEOUT)
            code, output = p.returncode, (p.stdout + p.stderr).strip()
        except (OSError, subprocess.TimeoutExpired) as e:
            code, output = -1, f"{type(e).__name__}: {e}"
        self.last = time.time()
        if code == 0:
            self.sent.update({f.name: digest[f.name] for f in new})
        names = [f.name[:-3] for f in new]
        self.log(f"Отправка {label}: {archive.name}, {len(new)} тест(ов) {' '.join(names)} → "
                 f"{'ок' if code == 0 else f'ошибка {code}'}{': ' + output[-200:] if output else ''}")
        return {"label": label, "archive": str(archive), "tests": names, "returncode": code, "output": output[-500:]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Отправить новые контртесты через SUBMIT_CMD")
    ap.add_argument("--problems", type=Path, default=PROBLEMS_DIR)
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все в --problems)")
    a = ap.parse_args(argv)
    command = submit_command()
    if not command:
        sys.exit("SUBMIT_CMD не задан: например SUBMIT_CMD='python client.py submit {zip}'")
    try:
        r = Submitter(command, a.problems, RUNS_DIR / "submit", tasks=a.tasks).submit("вручную")
    except ValueError as e:
        sys.exit(str(e))
    if r is None:
        console("Новых тестов для отправки нет")
        return 0
    return 0 if r["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
