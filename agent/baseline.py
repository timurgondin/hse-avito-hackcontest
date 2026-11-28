"""Бейзлайн: один запрос к LLM на пару (задача, неправильное решение) -> тест -> судья.

    python -m agent.baseline --tasks 4             # сначала одна задача, проверить, что всё едет
    python -m agent.baseline                       # все задачи
    python -m agent.baseline --save                # взломы -> problems/N/found/N-K.in (уже найденные не трогает)
    python -m agent.baseline --cot                 # вариант «сначала найди ошибку, потом тест» (для сравнения)
    python -m agent.baseline --dry --tasks 4       # показать промпт и ничего не отправлять

Лог: runs/baseline-<время>.jsonl, по строке на пару (вердикт, токены, время, ответ модели) + строка-итог.
В конце печатается таблица задач × решений и X/50.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from agent import config
from agent.judge import Judge, last_line
from agent.logger import console, write_jsonl
from agent.parsing import BASELINE_FENCE as FENCE, extract_test
from agent.problem import LANG, source, task_dirs
from agent.strategies.baseline import PROMPT, TAIL_COT, TAIL_PLAIN, attack, build_prompt

__all__ = ["FENCE", "LANG", "PROMPT", "TAIL_COT", "TAIL_PLAIN", "attack", "build_prompt", "extract_test",
           "main", "print_table", "source", "task_dirs"]


def print_table(results: list[dict]) -> None:
    by = {(r["task"], r["k"]): r for r in results}
    tasks = sorted({r["task"] for r in results}, key=lambda s: int(s) if s.isdigit() else 0)
    ks = sorted({r["k"] for r in results}, key=int)
    console("\nзадача " + "".join(f"{k:>14}" for k in ks))
    for t in tasks:
        cells = []
        for k in ks:
            r = by.get((t, k))
            cells.append("" if r is None else (r["verdict"] if r.get("hack") else r["verdict"].lower()))
        console(f"{t:<7}" + "".join(f"{c:>14}" for c in cells))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Бейзлайн: один запрос к LLM на пару")
    ap.add_argument("--problems", type=Path, default=config.PROBLEMS_DIR)
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    ap.add_argument("-j", "--workers", type=int, default=config.BASELINE_WORKERS, help="параллельных запросов к LLM")
    ap.add_argument("--max-tokens", type=int, default=config.BASELINE_MAX_TOKENS)
    ap.add_argument("--temperature", type=float, default=config.LLM_TEMPERATURE)
    ap.add_argument("--cot", action="store_true", help="просить сначала объяснить ошибку")
    ap.add_argument("--save", action="store_true", help="сохранять взломы в problems/N/found/")
    ap.add_argument("--dry", action="store_true", help="напечатать первый промпт и выйти")
    a = ap.parse_args(argv)

    dirs = task_dirs(a.problems, a.tasks)
    if not dirs:
        sys.exit(f"нет задач в {a.problems}")
    if a.dry:
        console(build_prompt(dirs[0], "1", a.cot))
        return 0

    judges, results = {}, []
    for d in dirs:
        try:
            judges[d.name] = Judge(d)
        except Exception as e:  # noqa: BLE001  например, не скомпилировалось
            console(f"[baseline] задача {d.name} пропущена: {e}", file=sys.stderr)
    pairs = [(j, k) for j in judges.values() for k in j.wrong]
    for j in judges.values():  # несобравшиеся решения тоже считаем в знаменателе
        results += [{"task": j.n, "k": k, "verdict": "COMPILE_ERROR", "why": last_line(e)} for k, e in j.broken.items()]

    stamp = time.strftime("%Y%m%d-%H%M%S")
    log = config.RUNS_DIR / f"baseline-{stamp}.jsonl"
    log.parent.mkdir(exist_ok=True)
    t0 = time.time()
    console(f"[baseline] {len(pairs)} пар к LLM, {a.workers} потоков, лог {log}")
    with ThreadPoolExecutor(a.workers) as ex, log.open("w") as f:
        for r in results:
            write_jsonl(f, r)
        futs = {ex.submit(attack, j, k, a): (j.n, k) for j, k in pairs}
        for fut in as_completed(futs):
            n, k = futs[fut]
            try:
                r = fut.result()
            except Exception as e:  # noqa: BLE001  баг в судье и т.п. — не роняем весь прогон
                r = {"task": n, "k": k, "verdict": "ERROR", "why": f"{type(e).__name__}: {e}"[:300]}
            results.append(r)
            write_jsonl(f, r)
            f.flush()
            u = r.get("usage") or {}
            mark = "HACK" if r.get("hack") else "    "
            console(f"{n}-{k:<3} {mark} {r['verdict']:<10} "
                    f"{u.get('prompt_tokens', 0):>6}+{u.get('completion_tokens', 0):<5} "
                  f"{r.get('dt', 0):>5.1f}s  {' '.join(str(r.get('why', '')).split())[:90]}")

        hacks = [r for r in results if r.get("hack")]
        tok_p = sum((r.get("usage") or {}).get("prompt_tokens", 0) for r in results)
        tok_c = sum((r.get("usage") or {}).get("completion_tokens", 0) for r in results)
        counts: dict[str, int] = {}
        for r in results:
            counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
        summary = {"summary": True, "strategy": "baseline-cot" if a.cot else "baseline", "hacked": len(hacks),
                   "pairs": len(results), "verdicts": counts, "prompt_tokens": tok_p, "completion_tokens": tok_c,
                   "minutes": round((time.time() - t0) / 60, 1), "temperature": a.temperature,
                   "max_tokens": a.max_tokens}
        write_jsonl(f, summary)

    print_table(results)
    console(f"\nВзломано: {len(hacks)}/{len(results)}   вердикты: {counts}")
    console(f"Токены: {tok_p} prompt + {tok_c} completion = {tok_p + tok_c};  время {summary['minutes']} мин")
    if any(r.get("valid") is None for r in hacks):
        console("Валидаторов нет: взломы не проверены на ограничения, окончательно их проверит только тест-система.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
