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
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from agent import llm
from agent.judge import Judge, last_line

LANG = {".py": "python", ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp"}

PROMPT = """Ты ищешь контртест (взлом) к неправильному решению олимпиадной задачи.

## Условие
{statement}

## Правильное решение
```{lang_c}
{correct}
```

## Неправильное решение
```{lang_w}
{wrong}
```

Найди входные данные, на которых неправильное решение выдаёт неверный ответ, падает с ошибкой \
или не укладывается в лимит времени, а правильное решение работает верно.
Тест обязан строго соответствовать формату ввода и всем ограничениям из условия.
{tail}"""

TAIL_PLAIN = "Выведи только тест: один блок ``` с входными данными, без пояснений."
TAIL_COT = ("Сначала кратко (до 10 строк) объясни, в чём ошибка неправильного решения и какой вход её проявит. "
            "Затем выведи тест: один блок ``` с входными данными, без пояснений внутри блока.")

FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def source(task: Path, name: str) -> Path:
    for f in sorted(task.glob(f"{task.name}-{name}.*")):
        if f.suffix in LANG:
            return f
    raise FileNotFoundError(f"{task}/{task.name}-{name}.*")


def build_prompt(task: Path, k: str, cot: bool) -> str:
    c, w = source(task, "correct"), source(task, k)
    return PROMPT.format(
        statement=(task / "statement.md").read_text(encoding="utf-8").strip(),
        lang_c=LANG[c.suffix], correct=c.read_text(encoding="utf-8").strip(),
        lang_w=LANG[w.suffix], wrong=w.read_text(encoding="utf-8").strip(),
        tail=TAIL_COT if cot else TAIL_PLAIN,
    )


def extract_test(text: str) -> str | None:
    """Последний блок ``` в ответе = тест. Пустые строки по краям убираем, перевод строки в конце ставим."""
    blocks = FENCE.findall(text)
    if not blocks:
        return None
    t = blocks[-1].strip("\n")
    return t + "\n" if t.strip() else None


def attack(j: Judge, k: str, a) -> dict:
    rec = {"task": j.n, "k": k, "strategy": "baseline-cot" if a.cot else "baseline"}
    t0 = time.time()
    try:
        text, usage = llm.ask([{"role": "user", "content": build_prompt(j.task, k, a.cot)}],
                              max_tokens=a.max_tokens, temperature=a.temperature, tag=f"{rec['strategy']} {j.n}-{k}")
    except Exception as e:  # noqa: BLE001  клиент уже сделал ретраи
        return {**rec, "verdict": "LLM_ERROR", "why": f"{type(e).__name__}: {e}"[:300], "dt": round(time.time() - t0, 1)}
    rec.update(usage=usage, answer=text)
    inp = extract_test(text)
    if inp is None:
        why = "ответ обрезан по max_tokens" if usage.get("finish") == "length" else "в ответе нет блока ```"
        return {**rec, "verdict": "NO_TEST", "why": why, "dt": round(time.time() - t0, 1)}
    v = j.judge(inp, [k])[k]
    saved = j.save(k, inp) if a.save and v.hack else None
    return {**rec, "verdict": v.verdict, "hack": v.hack, "why": v.why, "valid": v.valid,
            "test_bytes": len(inp.encode()), "test_head": inp[:300], "saved": str(saved) if saved else None,
            "dt": round(time.time() - t0, 1)}


def task_dirs(root: Path, only: list[str] | None) -> list[Path]:
    ds = [d for d in root.iterdir() if (d / "statement.md").exists() and (not only or d.name in only)]
    return sorted(ds, key=lambda d: (not d.name.isdigit(), int(d.name) if d.name.isdigit() else 0, d.name))


def print_table(results: list[dict]) -> None:
    by = {(r["task"], r["k"]): r for r in results}
    tasks = sorted({r["task"] for r in results}, key=lambda s: int(s) if s.isdigit() else 0)
    ks = sorted({r["k"] for r in results}, key=int)
    print("\nзадача " + "".join(f"{k:>14}" for k in ks))
    for t in tasks:
        cells = []
        for k in ks:
            r = by.get((t, k))
            cells.append("" if r is None else (r["verdict"] if r.get("hack") else r["verdict"].lower()))
        print(f"{t:<7}" + "".join(f"{c:>14}" for c in cells))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Бейзлайн: один запрос к LLM на пару")
    ap.add_argument("--problems", type=Path, default=Path("problems"))
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    ap.add_argument("-j", "--workers", type=int, default=4, help="параллельных запросов к LLM")
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--cot", action="store_true", help="просить сначала объяснить ошибку")
    ap.add_argument("--save", action="store_true", help="сохранять взломы в problems/N/found/")
    ap.add_argument("--dry", action="store_true", help="напечатать первый промпт и выйти")
    a = ap.parse_args(argv)

    dirs = task_dirs(a.problems, a.tasks)
    if not dirs:
        sys.exit(f"нет задач в {a.problems}")
    if a.dry:
        print(build_prompt(dirs[0], "1", a.cot))
        return 0

    judges, results = {}, []
    for d in dirs:
        try:
            judges[d.name] = Judge(d)
        except Exception as e:  # noqa: BLE001  например, не скомпилировалось
            print(f"[baseline] задача {d.name} пропущена: {e}", file=sys.stderr)
    pairs = [(j, k) for j in judges.values() for k in j.wrong]
    for j in judges.values():  # несобравшиеся решения тоже считаем в знаменателе
        results += [{"task": j.n, "k": k, "verdict": "COMPILE_ERROR", "why": last_line(e)} for k, e in j.broken.items()]

    stamp = time.strftime("%Y%m%d-%H%M%S")
    log = Path("runs") / f"baseline-{stamp}.jsonl"
    log.parent.mkdir(exist_ok=True)
    t0 = time.time()
    print(f"[baseline] {len(pairs)} пар к LLM, {a.workers} потоков, лог {log}")
    with ThreadPoolExecutor(a.workers) as ex, log.open("w") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        futs = {ex.submit(attack, j, k, a): (j.n, k) for j, k in pairs}
        for fut in as_completed(futs):
            n, k = futs[fut]
            try:
                r = fut.result()
            except Exception as e:  # noqa: BLE001  баг в судье и т.п. — не роняем весь прогон
                r = {"task": n, "k": k, "verdict": "ERROR", "why": f"{type(e).__name__}: {e}"[:300]}
            results.append(r)
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            u = r.get("usage") or {}
            mark = "HACK" if r.get("hack") else "    "
            print(f"{n}-{k:<3} {mark} {r['verdict']:<10} {u.get('prompt_tokens', 0):>6}+{u.get('completion_tokens', 0):<5} "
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
        f.write(json.dumps(summary, ensure_ascii=False) + "\n")

    print_table(results)
    print(f"\nВзломано: {len(hacks)}/{len(results)}   вердикты: {counts}")
    print(f"Токены: {tok_p} prompt + {tok_c} completion = {tok_p + tok_c};  время {summary['minutes']} мин")
    if any(r.get("valid") is None for r in hacks):
        print("Валидаторов нет: взломы не проверены на ограничения, окончательно их проверит только тест-система.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
