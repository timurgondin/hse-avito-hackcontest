"""Приводит вход харнесса к папке задач, которую понимает `python -m agent --problems <папка>`.

    python -m agent.intake <путь> [<путь> ...]   # печатает папку задач

Вход может быть:
  * папкой с задачами (`<папка>/N/statement.md`, `N-correct.*`, `N-1.*` …) — используется на месте;
  * папкой одной задачи (`statement.md` и `N-*.py|cpp` внутри);
  * несколькими такими папками;
  * архивом .zip / .tar / .tar.gz / .tgz с любой из этих раскладок, в том числе внутри вложенной папки.

Всё, что не является готовой папкой задач, собирается в `workspace/<имя>/N/`. Имя стабильно для одного и того
же входа, поэтому повторный запуск продолжает с найденных тестов и памяти раундов, а не начинает заново.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

from agent.config import STATEMENT_FILE

WORKSPACE = Path("workspace")
SOURCES = (".py", ".cpp", ".cc", ".cxx")
_CORRECT = re.compile(r"^(\d+)-correct\.(py|cpp|cc|cxx)$")
_STATEMENT_ALT = ("statement.txt", "statement.MD", "README.md", "problem.md")
_ARCHIVES = (".zip", ".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz")


def task_number(d: Path) -> str | None:
    """Номер задачи по файлу N-correct.* (имя папки может быть любым), иначе по имени папки."""
    for f in sorted(d.iterdir()):
        m = _CORRECT.match(f.name)
        if m and f.is_file():
            return m.group(1)
    return d.name if d.name.isdigit() and any(d.glob(f"{d.name}-*")) else None


def is_task(d: Path) -> bool:
    return d.is_dir() and task_number(d) is not None and (
        (d / STATEMENT_FILE).exists() or any((d / n).exists() for n in _STATEMENT_ALT))


def is_problems_root(d: Path) -> bool:
    """Готовая папка задач: подпапки N с statement.md, имя подпапки совпадает с номером в именах файлов."""
    tasks = [c for c in d.iterdir() if c.is_dir() and (c / STATEMENT_FILE).exists()] if d.is_dir() else []
    return bool(tasks) and all(task_number(c) == c.name for c in tasks)


def find_tasks(root: Path) -> list[Path]:
    """Все папки задач внутри root (сам root тоже может быть задачей)."""
    found = [root] if is_task(root) else []
    found += [d for d in sorted(root.rglob("*")) if is_task(d) and "__MACOSX" not in d.parts]
    return found


def _safe_extract(archive: Path, dest: Path) -> None:
    """Распаковка без выхода за dest (../ и абсолютные пути в архиве)."""
    dest = dest.resolve()
    name = archive.name.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            for m in z.namelist():
                if not (dest / m).resolve().is_relative_to(dest):
                    raise ValueError(f"{archive}: недопустимый путь в архиве: {m}")
            z.extractall(dest)
        return
    with tarfile.open(archive) as t:
        for m in t.getmembers():
            if not (dest / m.name).resolve().is_relative_to(dest) or m.issym() or m.islnk():
                raise ValueError(f"{archive}: недопустимый элемент архива: {m.name}")
        if hasattr(tarfile, "data_filter"):
            t.extractall(dest, filter="data")
        else:
            t.extractall(dest)


def _copy_task(src: Path, dst_root: Path) -> str:
    n = task_number(src)
    dst = dst_root / n
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.is_file():  # artifacts/ и found/ из прошлых запусков в dst не трогаем
            shutil.copy2(f, dst / f.name)
        elif f.is_dir() and f.name in ("artifacts", "found") and not (dst / f.name).exists():
            shutil.copytree(f, dst / f.name)
    if not (dst / STATEMENT_FILE).exists():
        alt = next(dst / a for a in _STATEMENT_ALT if (dst / a).exists())
        shutil.copy2(alt, dst / STATEMENT_FILE)
    return n


def _workspace_name(paths: list[Path]) -> str:
    stem = paths[0].name
    for ext in _ARCHIVES:
        if stem.lower().endswith(ext):
            stem = stem[: -len(ext)]
            break
    stem = re.sub(r"[^\w.-]+", "_", stem) or "tasks"
    digest = hashlib.sha1("\n".join(sorted(str(p.resolve()) for p in paths)).encode()).hexdigest()[:6]
    return f"{stem}-{digest}"


def prepare(paths: list[Path], workspace: Path = WORKSPACE) -> Path:
    """Папка задач для --problems. ValueError с понятным текстом, если задач во входе нет."""
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise ValueError(f"нет такого пути: {', '.join(missing)}")
    if len(paths) == 1 and is_problems_root(paths[0]):
        return paths[0]
    out = workspace / _workspace_name(paths)
    seen: dict[str, Path] = {}
    with tempfile.TemporaryDirectory(prefix="intake-") as tmp:
        for i, p in enumerate(paths):
            root = p
            if p.is_file():
                if not p.name.lower().endswith(_ARCHIVES):
                    raise ValueError(f"{p}: ожидается папка или архив ({', '.join(_ARCHIVES)})")
                root = Path(tmp) / str(i)
                root.mkdir()
                _safe_extract(p, root)
            tasks = find_tasks(root)
            if not tasks:
                raise ValueError(f"{p}: не нашёл задач (папка с statement.md и N-correct.*, N-1.* …)")
            for t in tasks:
                n = task_number(t)
                if n in seen and seen[n] != t:
                    raise ValueError(f"задача {n} встречается дважды: {seen[n]} и {t}")
                seen[n] = t
                _copy_task(t, out)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Собрать папку задач из папок и архивов")
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--workspace", type=Path, default=WORKSPACE)
    a = ap.parse_args(argv)
    try:
        out = prepare(a.paths, a.workspace)
    except (ValueError, zipfile.BadZipFile, tarfile.TarError) as e:
        print(f"intake: {e}", file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
