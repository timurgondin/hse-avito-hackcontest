"""Сохранение памяти раундов и следующего seed для стресса и мутаций.

Папку задаёт вызывающий: config.memory_dir(problems) разводит онлайн-задачи и задачи финала с теми же номерами.
"""
import json
from pathlib import Path

from agent.config import MEMORY_DIR


def load_mem(name: str, directory: Path = MEMORY_DIR) -> dict:
    f = directory / f"{name}.json"
    return json.loads(f.read_text()) if f.exists() else {}

def save_mem(name: str, data: dict, directory: Path = MEMORY_DIR) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
