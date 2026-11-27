"""Обёртка над LLM API хакатона: каждый вызов пишется в runs/llm_calls.jsonl (токены, время).

Проверка связи:  python -m agent.llm "Скажи привет"

Из кода:
    from agent import llm
    text, usage = llm.ask([{"role": "user", "content": "..."}], max_tokens=2048, tag="baseline 4-2")
    text = llm.chat(messages)        # то же, только текст
"""
import json
import os
import sys
import threading
import time
from pathlib import Path

import openai
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = os.environ.get("LLM_BASE_URL", "https://hack-contest.hse-hack-club.ru/v1")
MODEL = "Qwen/Qwen3-Coder-Next"  # по правилам в пайплайне только эта модель
LOG_PATH = Path(os.environ.get("LLM_LOG", "runs/llm_calls.jsonl"))

_client = None
_lock = threading.Lock()


class QuotaError(RuntimeError):
    """Кончилась квота (часовой лимит токенов). Прогон надо остановить и продолжить позже."""


def _is_quota(e: Exception) -> bool:
    if isinstance(e, openai.RateLimitError):
        return True
    if isinstance(e, openai.APIStatusError) and e.status_code in (402, 403, 429):
        msg = str(e).lower()
        return any(w in msg for w in ("quota", "limit", "лимит", "квот", "token"))
    return False


def client() -> OpenAI:
    global _client
    if _client is None:
        key = os.environ.get("TEAM_API_KEY")
        if not key:
            sys.exit("TEAM_API_KEY не задан: положи его в .env")
        # сам клиент повторяет запрос при обрыве связи, 429 и 5xx с экспоненциальной паузой
        _client = OpenAI(base_url=BASE_URL, api_key=key, max_retries=4, timeout=300)
    return _client


def ask(messages, max_tokens=2048, temperature=0.2, tag="") -> tuple[str, dict]:
    """Один запрос к модели. Возвращает (текст, usage). usage: prompt_tokens, completion_tokens, total_tokens."""
    t0 = time.time()
    try:
        r = client().chat.completions.create(
            model=MODEL, messages=messages, max_tokens=max_tokens, temperature=temperature
        )
    except Exception as e:  # noqa: BLE001
        if _is_quota(e):
            raise QuotaError(str(e)[:300]) from e
        raise
    text = r.choices[0].message.content or ""
    usage = r.usage.model_dump() if r.usage else {}
    rec = {
        "ts": round(t0, 2), "dt": round(time.time() - t0, 2), "tag": tag,
        "max_tokens": max_tokens, "temperature": temperature,
        "finish": r.choices[0].finish_reason, "usage": usage,
    }
    with _lock:  # ask() зовут из нескольких потоков
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    usage["finish"] = r.choices[0].finish_reason
    return text, usage


def chat(messages, **kw) -> str:
    return ask(messages, **kw)[0]


if __name__ == "__main__":
    prompt = " ".join(sys.argv[1:]) or "Ответь одним словом: работает?"
    text, usage = ask([{"role": "user", "content": prompt}], max_tokens=64, tag="smoke")
    print(text)
    print(usage, file=sys.stderr)
