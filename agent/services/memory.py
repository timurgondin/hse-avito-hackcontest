"""Сохранение памяти раундов и следующего seed для стресс-фазы."""
import json
from pathlib import Path


MEMORY_DIR = Path("runs") / "memory"

def load_mem(name: str) -> dict:
    f = MEMORY_DIR / f"{name}.json"
    return json.loads(f.read_text()) if f.exists() else {}

def save_mem(name: str, data: dict) -> None:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    (MEMORY_DIR / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
