"""Собрать контртесты в zip для тест-системы.

По умолчанию архив собирается только из тестов, уже подтверждённых платформой
в ``problems/submission.json``.  Это важно: ``found/`` также содержит свежие
локальные кандидаты и тесты, которые платформа уже отвергла.

    python -m agent.pack [out.zip]                 # только accepted
    python -m agent.pack --candidates out.zip      # accepted + candidate
    python -m agent.pack --all out.zip             # все found/, небезопасно

После отправки обнови статус теста в manifest.  Не добавляй туда новый тест
как ``accepted`` до результата платформы.
"""
from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path

NAME_RE = re.compile(r"^\d+-\d+\.in$")
MANIFEST = Path("problems") / "submission.json"
PACKABLE = {"accepted"}


def load_manifest(path: Path) -> dict[str, str]:
    """Return ``filename -> status`` and reject malformed manifests early."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise SystemExit(f"Нет manifest {path}; используй --all только для диагностического архива") from e
    except json.JSONDecodeError as e:
        raise SystemExit(f"Не читается manifest {path}: {e}") from e
    if data.get("version") != 1 or not isinstance(data.get("tests"), dict):
        raise SystemExit(f"{path}: ожидается {{'version': 1, 'tests': {{...}}}}")
    tests = data["tests"]
    if any(not NAME_RE.fullmatch(name) or not isinstance(status, str) for name, status in tests.items()):
        raise SystemExit(f"{path}: имена должны иметь вид N-K.in, статусы — строки")
    return tests


def choose_files(all_files: list[Path], statuses: dict[str, str], *, include_candidates: bool, all_found: bool) -> tuple[list[Path], list[Path]]:
    """Select safe files; return (included, deliberately excluded)."""
    if all_found:
        return all_files, []
    allowed = set(PACKABLE)
    if include_candidates:
        allowed.add("candidate")
    included = [f for f in all_files if statuses.get(f.name) in allowed]
    excluded = [f for f in all_files if f not in included]
    missing = sorted(name for name, status in statuses.items() if status in allowed and not any(f.name == name for f in all_files))
    if missing:
        raise SystemExit(f"Manifest ссылается на отсутствующие тесты: {' '.join(missing)}")
    return included, excluded


def main(argv: list[str] | None = None):
    ap = argparse.ArgumentParser(description="Собрать подтверждённые контртесты")
    ap.add_argument("out", nargs="?", type=Path, default=Path("submit.zip"))
    ap.add_argument("--manifest", type=Path, default=MANIFEST)
    ap.add_argument("--candidates", action="store_true", help="добавить явно отмеченные candidate")
    ap.add_argument("--all", action="store_true", help="добавить все found/, включая отклонённые; только для диагностики")
    a = ap.parse_args(argv)
    if a.candidates and a.all:
        ap.error("--candidates и --all взаимоисключающие")
    out = a.out
    files = sorted(Path("problems").glob("*/found/*.in"))
    bad = [f for f in files if not NAME_RE.match(f.name)]
    if bad:
        raise SystemExit(f"Неверные имена (нужно N-K.in): {bad}")
    names = [f.name for f in files]
    dups = {n for n in names if names.count(n) > 1}
    if dups:
        raise SystemExit(f"Дубликаты: {dups}")
    statuses = {} if a.all else load_manifest(a.manifest)
    files, excluded = choose_files(files, statuses, include_candidates=a.candidates, all_found=a.all)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arcname=f.name)  # без папок — так требует система
    print(f"{out}: {len(files)} тест(ов): {' '.join(f.name for f in files)}")
    if excluded:
        policy = "accepted" + (" или candidate" if a.candidates else "")
        details = " ".join(f"{f.name}={statuses.get(f.name, 'untracked')}" for f in excluded)
        print(f"Не включены {len(excluded)} found/-тест(ов): разрешены только статусы {policy}"
              f" ({details}).")


if __name__ == "__main__":
    main()
