"""Воспроизводимые входы и снимки поведения, без запросов к модели."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ["PYTHON_DOTENV_DISABLED"] = "1"

from agent import baseline, judge, llm, prompts, run
from agent.agents.analyst import analyst, format_memory
from agent.agents.critic import critic
from agent.agents.generator import oneshot, repair_feedback, repair_generator, writer
from agent.config import Config
from agent.models import Hypothesis, HypResult
from agent.parsing import extract_generator_code, parse_spec
from agent.problem import source, statement
from agent.services.gen_prep import prepare_generator, repair_stdlib_imports
from agent.services.static_signals import static_signals as code_signals

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
PAIR_FIXTURE = RUNS / "agent-20261128-155650" / "3-2"
GOLDEN = Path(__file__).parent / "golden"
TASKS = [str(n) for n in range(1, 11)]

CRITIQUE = """### Гипотеза 2
class: logic
type: WA
trigger: выбран другой переход

### Гипотеза 2
class: edge
type: WA
trigger: дубликат

### Гипотеза 99
class: edge
type: RE
trigger: отсутствующий номер
"""


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def no_llm(*args, **kwargs):
    raise AssertionError("Попытка обратиться к LLM в офлайн-тесте")


def copy_repo(target: Path) -> Path:
    target.mkdir()
    for name in ("agent", "problems"):
        shutil.copytree(ROOT / name, target / name, ignore=shutil.ignore_patterns("__pycache__"))
    return target


def cli(cwd: Path, module: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", module, *args], cwd=cwd,
        env={**os.environ, "PYTHONPATH": str(cwd), "COLUMNS": "80"},
        capture_output=True, text=True, encoding="utf-8",
    )


def invoke(role, answer: str, *args, calls=None, finish="stop"):
    def reply(messages, **kw):
        if calls is not None:
            calls.append({"messages": messages, **kw})
        return answer, {"total_tokens": 13, "finish": finish}
    with patch.object(llm, "ask", reply):
        return role(*args)


def judge_context(n: str):
    task = ROOT / "problems" / n
    tl, ml = judge.limits(task)
    return SimpleNamespace(task=task, tl=tl, ml=ml, max_input=judge.input_limit(task))


def raw_prompts() -> dict[str, str]:
    out = {}
    for label, mod in (("prompts", prompts), ("baseline", baseline)):
        for name in sorted(n for n in vars(mod) if n.isupper()):
            value = getattr(mod, name)
            if isinstance(value, str):
                out[f"{label}/{name}"] = value
            elif isinstance(value, dict) and name in ("EXPERTS", "GENERATOR_ADVICE"):
                for key, text in value.items():
                    out[f"{label}/{name}/{key}"] = text
    return out


def rendered_prompts() -> dict[str, str]:
    j = judge_context("4")
    h = Hypothesis(1, "logic", "WA", "малый рюкзак", "неверный переход", "два предмета", "неприменимо")
    r = HypResult(1, h.cls, h.type, h.trigger, tests=2, verdicts={"OK": 2}, sample_ok="1 2\n1\n1\n")
    memory = [{**asdict(h), **asdict(r)}]
    rendered = {}
    for name, role, args in (
        ("analyst-cot", analyst, (j, "1", memory, Config(), "analyst")),
        ("analyst-none", analyst, (j, "1", memory, Config(cot=False), "analyst")),
        ("critic", critic, (j, "1", [h], Config(), "critic")),
        ("writer-advice", writer, (j, "1", h, Config(), "writer")),
        ("writer-no-advice", writer, (j, "1", h, Config(experts=False), "writer")),
        ("repair", repair_generator, (j, "1", h, repair_feedback(r, j), "repair")),
        ("oneshot", oneshot, (j, "1", memory, Config(), "oneshot")),
    ):
        captured = []
        invoke(role, "", *args, calls=captured)
        rendered[name] = captured[0]["messages"][0]["content"]

    captured = []
    invoke(analyst, "", j, "1", memory, Config(), "analyst", calls=captured, finish="length")
    rendered["analyst-salvage"] = captured[1]["messages"][-1]["content"]
    rendered["memory"] = prompts.MEMORY.format(items=format_memory(memory, j.tl))
    rendered["spec"] = prompts.SPEC.format(statement=statement(j.task))
    rendered["spec-repair"] = prompts.SPEC_REPAIR.format(problems="- валидатор отклонил пример")
    rendered["baseline-plain"] = baseline.build_prompt(j.task, "1", False)
    rendered["baseline-cot"] = baseline.build_prompt(j.task, "1", True)
    return rendered


def parsed_answers() -> dict:
    cfg = Config()
    hs = {}
    result = {}
    for f in sorted(RUNS.glob("**/r*-analyst.md")):
        j = judge_context(f.parent.name.split("-")[0])
        k = f.parent.name.split("-")[1]
        answer = read(f)
        hyps, _, _ = invoke(analyst, answer, j, k, [], cfg, "analyst")
        hs[f] = hyps
        result[str(f.relative_to(ROOT))] = [asdict(h) for h in hyps]
    for f in sorted(RUNS.glob("**/r*-*.md")):
        rel = str(f.relative_to(ROOT))
        rnd, _, name = f.stem.partition("-")
        if name in ("analyst", "critic"):
            continue
        answer = read(f)
        if name == "writer":
            result[rel] = extract_generator_code(answer)
            continue
        n, k = f.parent.name.split("-")
        j = judge_context(n)
        if name == "oneshot":
            hyps, _, _ = invoke(oneshot, answer, j, k, [], cfg, "oneshot")
            result[rel] = [asdict(h) for h in hyps]
            continue
        match = re.fullmatch(r"h(\d+)-(writer|repair)", name)
        if match:
            idx, role = match.groups()
            h = next(h for h in hs[f.with_name(f"{rnd}-analyst.md")] if h.idx == int(idx))
            if role == "writer":
                result[rel] = invoke(writer, answer, j, k, h, cfg, role)[0]
            else:
                result[rel] = invoke(repair_generator, answer, j, k, h, "телеметрия", role)[0]

    critiques = sorted(RUNS.glob("**/r*-critic.md"))
    if critiques:
        critique_fixtures = [(str(f.relative_to(ROOT)), read(f), f) for f in critiques]
    else:
        critique_fixtures = [("synthetic-critic", CRITIQUE, RUNS / "agent-20261128-154745" / "3-2" / "r1-critic.md")]
    for key, answer, f in critique_fixtures:
        n, k = f.parent.name.split("-")
        orig = hs[f.with_name(f.name.replace("-critic", "-analyst"))]
        hyps, _, _ = invoke(critic, answer, judge_context(n), k, orig, cfg, "critic")
        result[key] = [asdict(h) for h in hyps]

    for f in sorted(RUNS.glob("baseline-*.jsonl")):
        answers = [r["answer"] for line in read(f).splitlines() if "answer" in (r := json.loads(line))]
        result[str(f.relative_to(ROOT))] = [
            {"spec": parse_spec(answer), "test": baseline.extract_test(answer)} for answer in answers
        ]
    return result


def generator_prep() -> dict:
    return {
        str(f.relative_to(ROOT)): {
            "prepare": prepare_generator(read(f)),
            "imports": repair_stdlib_imports(read(f)),
        }
        for f in sorted(RUNS.glob("**/*.py"))
    }


def static_signals() -> dict:
    return {
        f"{n}-{k}": code_signals(
            source(ROOT / "problems" / n, k), source(ROOT / "problems" / n, "correct")
        )
        for n in TASKS for k in map(str, range(1, 6))
    }


def helps(cwd: Path) -> dict:
    result = {}
    for name in ("run", "baseline", "judge", "pack", "verdicts"):
        p = cli(cwd, f"agent.{name}", "--help")
        # Сравниваем набор флагов, а не текст: argparse 3.13+ иначе пишет «-j, --workers WORKERS» и переносит строки.
        result[name] = {
            "returncode": p.returncode,
            "options": sorted(set(re.findall(r"(?<![\w-])--?[A-Za-z][\w-]*", p.stdout))),
            "stderr": p.stderr,
        }
    return result


def pack(cwd: Path) -> list[str]:
    archive = cwd / "x.zip"
    p = cli(cwd, "agent.pack", "-o", str(archive))
    assert p.returncode == 0, p.stderr
    with zipfile.ZipFile(archive) as z:
        return z.namelist()


def judge_found(cwd: Path, n: str) -> dict:
    p = cli(cwd, "agent.judge", f"problems/{n}", "--found", "--json")
    assert p.stdout or p.returncode == 2, p.stderr
    return {
        "returncode": p.returncode,
        "verdicts": [[r["k"], r["verdict"]] for s in p.stdout.splitlines() if (r := json.loads(s))],
    }


def smoke(cwd: Path, args: list[str], *, replay: bool = False) -> dict:
    responses = {
        "analyst 3-2 r1": "r1-analyst.md",
        "writer 3-2 r1 h1": "r1-h1-writer.md",
        "repair 3-2 r1 h1": "r1-h1-repair.md",
    }
    calls = []

    def reply(messages, *, max_tokens, tag, **kw):
        calls.append({"tag": tag, "max_tokens": max_tokens})
        if not replay or tag not in responses:
            return no_llm()
        return read(PAIR_FIXTURE / responses[tag]), {"total_tokens": 13, "finish": "stop"}

    original = Path.cwd()
    os.chdir(cwd)
    try:
        with patch.object(llm, "ask", reply), patch.object(llm, "client", no_llm):
            rc = run.main(args)
    finally:
        os.chdir(original)
    log, = (cwd / "runs").glob("agent-*/log.jsonl")
    events = [json.loads(line) for line in read(log).splitlines()]
    if replay:
        assert [c["tag"] for c in calls] == list(responses)
        assert any(e["kind"] == "round" for e in events)
    else:
        assert not calls
        assert all(e["kind"] not in ("judge_error", "spec_error") for e in events)
        records = [e for e in events if e["kind"] == "spec"]
        assert len(records) == 1 and records[0]["cached"]
    return {
        "returncode": rc,
        "calls": calls,
        "events": [{"kind": e["kind"], "keys": sorted(e)} for e in events],
    }


def cached_args(n: str) -> list[str]:
    return ["--tasks", n, "--rounds", "0", "--no-save", "--stress-time", "5", "--no-mutate"]


REPLAY_ARGS = [
    "--pairs", "3-2", "--rounds", "1", "--fresh-memory", "--no-save", "--no-stress",
    "--time", "5", "--tests", "20", "--no-mutate",
]
