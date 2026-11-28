"""Бейзлайн: один запрос, извлечение теста и проверка судьёй."""
from __future__ import annotations

import time
from pathlib import Path

from agent import llm
from agent.judge import Judge
from agent.parsing import extract_test
from agent.problem import LANG, source, statement
from agent.prompts import load


PROMPT = load("baseline")

TAIL_PLAIN = load("baseline_tail_plain")

TAIL_COT = load("baseline_tail_cot")

def build_prompt(task: Path, k: str, cot: bool) -> str:
    c, w = source(task, "correct"), source(task, k)
    return PROMPT.format(
        statement=statement(task),
        lang_c=LANG[c.suffix], correct=c.read_text(encoding="utf-8").strip(),
        lang_w=LANG[w.suffix], wrong=w.read_text(encoding="utf-8").strip(),
        tail=TAIL_COT if cot else TAIL_PLAIN,
    )

def attack(j: Judge, k: str, a) -> dict:
    rec = {"task": j.n, "k": k, "strategy": "baseline-cot" if a.cot else "baseline"}
    t0 = time.time()
    try:
        text, usage = llm.ask([{"role": "user", "content": build_prompt(j.task, k, a.cot)}],
                              max_tokens=a.max_tokens, temperature=a.temperature, tag=f"{rec['strategy']} {j.n}-{k}")
    except Exception as e:  # noqa: BLE001  клиент уже сделал ретраи
        return {**rec, "verdict": "LLM_ERROR", "why": f"{type(e).__name__}: {e}"[:300],
                "dt": round(time.time() - t0, 1)}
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
