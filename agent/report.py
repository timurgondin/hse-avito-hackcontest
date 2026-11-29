"""Сводка прогонов для замеров: кто что взломал, сколько стоило и чем кончились гипотезы.

    python -m agent.report                          # все runs/agent-* и runs/baseline-*
    python -m agent.report runs/agent-2026112*      # выбранные прогоны
    python -m agent.report --pairs                  # плюс матрица пар: какой прогон и каким приёмом взломал

Источник взлома пары — первый приём, который её взломал в этом прогоне:
stress, mutate (мутации фазы 0), writer / oneshot (генератор гипотезы), repair (генератор после ремонта),
around (мутации вокруг тестов гипотезы). Исходы гипотез считаются той же функцией, что пишет память раундов,
поэтому цифры в отчёте и то, что видит Аналитик, не расходятся. Здесь только чтение логов, без LLM и судьи.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from agent.agents.analyst import memory_status
from agent.config import PROBLEMS_DIR, RUN_LOG, RUNS_DIR
from agent.problem import solution_files, task_dirs

SOURCES = ("stress", "mutate", "writer", "oneshot", "repair", "around")
FLAGS = ("no_stress", "no_mutate", "no_cot", "no_experts", "critic", "no_repair", "oneshot", "retry_found")


def wanted_pairs(config: dict, problems: Path) -> set[str]:
    """Пары, которые прогон атаковал или мог атаковать: задачи из --tasks, отфильтрованные --pairs."""
    pairs = set(config.get("pairs") or [])
    out = set()
    for task in task_dirs(problems, config.get("tasks")):
        for k in solution_files(task):
            if k != "correct" and (not pairs or f"{task.name}-{k}" in pairs):
                out.add(f"{task.name}-{k}")
    return out


def result_source(result: dict, mode: str) -> str:
    if result["cls"] == "mutate":
        return "around"
    if result.get("via"):
        return result["via"]
    return "oneshot" if mode == "oneshot" else "writer"


def agent_run(path: Path, problems: Path) -> dict:
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    config = next((e for e in events if e["kind"] == "config"), {})
    summary = next((e for e in events if e["kind"] == "summary"), {})
    source: dict[str, str] = {}
    outcomes: Counter = Counter()
    spec_tokens = 0
    for e in events:
        if e["kind"] == "spec":
            spec_tokens += e.get("tokens", 0)
        elif e["kind"] in ("stress", "mutate"):
            for k in e["result"]["hacked"]:
                source.setdefault(f"{e['task']}-{k}", e["kind"])
        elif e["kind"] == "round":
            results = e["results"]
            for i, r in enumerate(results):
                for k in r["hacked"]:
                    source.setdefault(f"{e['task']}-{k}", result_source(r, e.get("mode", "")))
                if r["cls"] == "mutate":
                    continue
                around = results[i + 1] if i + 1 < len(results) and results[i + 1]["cls"] == "mutate" else None
                hacked = e["k"] in r["hacked"] or (around is not None and e["k"] in around["hacked"])
                outcomes["ВЗЛОМ" if hacked else memory_status(r)[0]] += 1
    closed = {p for p, st in summary.get("status", {}).items() if st == "было"}
    flags = [f for f in FLAGS if config.get(f)]
    flags += [f"rounds={config.get('rounds')}", f"hyp={config.get('hyp')}"]
    return {"name": path.parent.name, "mode": " ".join(flags), "pairs": wanted_pairs(config, problems) - closed,
            "source": source, "spec_tokens": spec_tokens,
            "tokens": summary.get("total_tokens") or sum(summary.get("tokens", {}).values()),
            "minutes": summary.get("minutes"), "outcomes": outcomes}


def baseline_run(path: Path) -> dict:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    summary = next((r for r in rows if r.get("summary")), {})
    pairs = {f"{r['task']}-{r['k']}" for r in rows if not r.get("summary")}
    source = {f"{r['task']}-{r['k']}": "baseline" for r in rows if not r.get("summary") and r.get("hack")}
    return {"name": path.stem, "mode": "один запрос на пару" + (" + cot" if summary.get("strategy") == "cot" else ""),
            "pairs": pairs, "source": source,
            "tokens": summary.get("prompt_tokens", 0) + summary.get("completion_tokens", 0), "spec_tokens": 0,
            "minutes": summary.get("minutes"), "outcomes": Counter()}


def table(runs: list[dict]) -> str:
    head = ["прогон", "режим", "взломано", *SOURCES, "токены", "из них Spec", "мин"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in runs:
        by = Counter(r["source"].values())
        lines.append("| " + " | ".join(map(str, [
            r["name"], r["mode"], f"{len(r['source'])}/{len(r['pairs'])}",
            *(by.get(s, "") for s in SOURCES), r["tokens"], r["spec_tokens"] or "", r["minutes"]])) + " |")
    return "\n".join(lines)


def outcome_table(runs: list[dict]) -> str:
    total = sum((r["outcomes"] for r in runs), Counter())
    n = sum(total.values())
    if not n:
        return "Гипотез в выбранных прогонах нет."
    lines = ["| исход гипотезы | число | доля |", "|---|---|---|"]
    lines += [f"| {k} | {v} | {100 * v / n:.0f}% |" for k, v in total.most_common()]
    return "\n".join(lines)


def pair_matrix(runs: list[dict]) -> str:
    pairs = sorted(set().union(*(r["pairs"] for r in runs)), key=lambda p: tuple(map(int, p.split("-"))))
    head = ["пара", *(r["name"] for r in runs)]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for p in pairs:
        lines.append("| " + " | ".join([p, *(r["source"].get(p, "·" if p in r["pairs"] else "") for r in runs)]) + " |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Сводка прогонов агента и бейзлайна")
    ap.add_argument("runs", nargs="*", type=Path, help="папки runs/agent-* или файлы runs/baseline-*.jsonl")
    ap.add_argument("--problems", type=Path, default=PROBLEMS_DIR)
    ap.add_argument("--pairs", action="store_true", help="матрица пар по прогонам")
    a = ap.parse_args(argv)
    paths = a.runs or sorted(RUNS_DIR.glob("baseline-*.jsonl")) + sorted(RUNS_DIR.glob("agent-*"))
    runs = []
    for p in paths:
        if p.is_dir() and (p / RUN_LOG).exists():
            runs.append(agent_run(p / RUN_LOG, a.problems))
        elif p.suffix == ".jsonl" and p.name.startswith("baseline-"):
            runs.append(baseline_run(p))
    if not runs:
        print("Нет прогонов с логом", file=sys.stderr)
        return 1
    print(table(runs))
    print()
    print(outcome_table(runs))
    if a.pairs:
        print()
        print(pair_matrix(runs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
