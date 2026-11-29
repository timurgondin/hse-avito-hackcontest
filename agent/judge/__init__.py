"""Публичный интерфейс судьи и запуска дочерних процессов."""
from agent.config import CORRECT_TL, CXX_COMPAT, CXXFLAGS, OUT_LIMIT, TLE_REF_MAX, VALIDATOR_TIMEOUT, WRONG_TL
from agent.problem import input_limit, limits
from .core import Judge, Verdict, task_validator, validate_input
from .sandbox import BUILD, CXX, HACKS, PYTHON, TLE_MARGIN, TOOL_ENV, Run, canonical_test, command, last_line, run, same_tokens

__all__ = [
    "BUILD", "CORRECT_TL", "CXX", "CXX_COMPAT", "CXXFLAGS", "HACKS", "OUT_LIMIT", "PYTHON", "TLE_MARGIN",
    "TLE_REF_MAX", "TOOL_ENV", "VALIDATOR_TIMEOUT", "WRONG_TL", "Judge", "Run", "Verdict", "command",
    "canonical_test", "input_limit", "last_line", "limits", "main", "run", "same_tokens", "task_validator", "validate_input",
]


def main(argv: list[str] | None = None) -> int:
    from .__main__ import main as judge_main

    return judge_main(argv)
