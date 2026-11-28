"""Печать под общей блокировкой и запись JSONL с исходными полями событий."""
from __future__ import annotations

import json
import threading
import time
from typing import TextIO


def write_jsonl(stream: TextIO, fields: dict, *, ts: int | float | None = None) -> None:
    if ts is not None:
        fields = {"ts": ts, **fields}
    stream.write(json.dumps(fields, ensure_ascii=False) + "\n")


class Logger:
    def __init__(self, stream: TextIO | None = None, *, flush=False):
        self.stream = stream
        self.flush = flush
        self.lock = threading.Lock()

    def __call__(self, *args, **kwargs) -> None:
        kwargs.setdefault("flush", self.flush)
        with self.lock:
            print(*args, **kwargs)

    def event(self, **fields) -> None:
        assert self.stream is not None
        with self.lock:
            write_jsonl(self.stream, fields, ts=round(time.time(), 1))
            self.stream.flush()


console = Logger()
