"""Снять эталон один раз на исходном коде до переноса: python -m tests.make_golden."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agent.judge import sandbox
from tests import snapshots as s


def dump(name, data):
    (s.GOLDEN / f"{name}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def write_prompts(directory, prompts):
    for name, value in prompts.items():
        path = s.GOLDEN / directory / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value.encode("utf-8"))


def main():
    if (s.GOLDEN / "smoke.json").exists():
        raise SystemExit("Эталон уже зафиксирован. Запускайте pytest для сравнения.")
    with TemporaryDirectory(prefix="contest-golden-") as tmp:
        root = Path(tmp)
        build = root / "build"
        with patch.dict(os.environ, {"JUDGE_BUILD": str(build)}), patch.object(sandbox, "BUILD", build):
            cwd = s.copy_repo(root / "cli")
            write_prompts("raw", s.raw_prompts())
            write_prompts("rendered", s.rendered_prompts())
            dump("classes", s.prompts.CLASSES)
            dump("answers", s.parsed_answers())
            dump("generator_prep", s.generator_prep())
            dump("static_signals", s.static_signals())
            dump("help", s.helps(cwd))
            dump("pack", s.pack(cwd))
            dump("judge", {n: s.judge_found(cwd, n) for n in s.TASKS})
            dump("smoke", {
                **{n: s.smoke(s.copy_repo(root / n), s.cached_args(n)) for n in ("3", "4")},
                "replay": s.smoke(s.copy_repo(root / "replay"), s.REPLAY_ARGS, replay=True),
            })


if __name__ == "__main__":
    main()
