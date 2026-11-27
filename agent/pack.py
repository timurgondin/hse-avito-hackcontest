"""Собрать найденные контртесты в zip для тест-системы.

Берёт все problems/*/found/*.in (имена вида <задача>-<решение>.in) и кладёт в корень архива.
Запуск:  python -m agent.pack [out.zip]
"""
import re
import sys
import zipfile
from pathlib import Path

NAME_RE = re.compile(r"^\d+-\d+\.in$")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "submit.zip")
    files = sorted(Path("problems").glob("*/found/*.in"))
    bad = [f for f in files if not NAME_RE.match(f.name)]
    if bad:
        sys.exit(f"Неверные имена (нужно N-K.in): {bad}")
    names = [f.name for f in files]
    dups = {n for n in names if names.count(n) > 1}
    if dups:
        sys.exit(f"Дубликаты: {dups}")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arcname=f.name)  # без папок — так требует система
    print(f"{out}: {len(files)} тест(ов): {' '.join(names)}")


if __name__ == "__main__":
    main()
