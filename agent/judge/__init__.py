"""Публичный интерфейс судьи и запуска дочерних процессов."""
from agent.problem import input_limit, limits
from .core import Judge, Verdict
from .sandbox import (BUILD, CORRECT_TL, CXX, CXX_COMPAT, CXXFLAGS, HACKS, OUT_LIMIT, PYTHON, TLE_MARGIN,
                      TLE_REF_MAX, TOOL_ENV, VALIDATOR_TIMEOUT, WRONG_TL, Run, command, last_line, run,
                      same_tokens)

__all__ = [
    "BUILD", "CORRECT_TL", "CXX", "CXX_COMPAT", "CXXFLAGS", "HACKS", "OUT_LIMIT", "PYTHON", "TLE_MARGIN",
    "TLE_REF_MAX", "TOOL_ENV", "VALIDATOR_TIMEOUT", "WRONG_TL", "Judge", "Run", "Verdict", "command",
    "input_limit", "last_line", "limits", "main", "run", "same_tokens",
]


def main(argv: list[str] | None = None) -> int:
    from .__main__ import main as judge_main

    return judge_main(argv)
