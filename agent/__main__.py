"""Запуск пакетного агента как python -m agent."""
from agent.run import main

if __name__ == "__main__":
    raise SystemExit(main(prog="run.py"))
