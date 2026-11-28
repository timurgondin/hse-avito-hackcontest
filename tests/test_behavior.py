"""Сравнение с эталонами, записанными до рефакторинга."""
import json

import pytest

from agent.judge import sandbox
from tests import snapshots as s


def compare(name, actual):
    expected = json.loads((s.GOLDEN / f"{name}.json").read_text(encoding="utf-8"))
    assert json.loads(json.dumps(actual, ensure_ascii=False)) == expected


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(s.llm, "ask", s.no_llm)
    monkeypatch.setattr(s.llm, "client", s.no_llm)


@pytest.fixture(scope="session")
def build_dir(tmp_path_factory):
    return tmp_path_factory.mktemp("build")


@pytest.fixture
def cli_repo(tmp_path, build_dir, monkeypatch):
    monkeypatch.setenv("JUDGE_BUILD", str(build_dir))
    monkeypatch.setattr(sandbox, "BUILD", build_dir)
    return s.copy_repo(tmp_path / "repo")


def test_prompt_constants():
    compare("classes", s.prompts.CLASSES)
    for name, value in s.raw_prompts().items():
        assert value.encode("utf-8") == (s.GOLDEN / "raw" / f"{name}.md").read_bytes(), name
    expected = {str(p.relative_to(s.GOLDEN / "raw").with_suffix("")) for p in (s.GOLDEN / "raw").rglob("*.md")}
    archived = {name for name in expected if name.startswith("prompts/EXPERTS/")}
    archived.add("prompts/EXPERTS_HEADER")
    assert s.raw_prompts().keys() == expected - archived
    assert not hasattr(s.prompts, "EXPERTS")
    assert not hasattr(s.prompts, "EXPERTS_HEADER")


def test_rendered_prompts():
    rendered = s.rendered_prompts()
    assert rendered.keys() == {p.stem for p in (s.GOLDEN / "rendered").glob("*.md")}
    for name, value in rendered.items():
        assert value.encode("utf-8") == (s.GOLDEN / "rendered" / f"{name}.md").read_bytes(), name


def test_parse_saved_answers():
    compare("answers", s.parsed_answers())


def test_prepare_saved_generators():
    compare("generator_prep", s.generator_prep())


def test_static_signals():
    compare("static_signals", s.static_signals())


def test_help(cli_repo):
    compare("help", s.helps(cli_repo))


def test_baseline_dry(cli_repo):
    p = s.cli(cli_repo, "agent.baseline", "--dry", "--tasks", "4")
    assert p.returncode == 0, p.stderr
    assert p.stdout.encode() == (s.GOLDEN / "rendered" / "baseline-plain.md").read_bytes() + b"\n"


def test_pack(cli_repo):
    compare("pack", s.pack(cli_repo))


@pytest.mark.slow
@pytest.mark.parametrize("n", s.TASKS)
def test_judge_found(cli_repo, n):
    expected = json.loads((s.GOLDEN / "judge.json").read_text(encoding="utf-8"))
    assert s.judge_found(cli_repo, n) == expected[n]


@pytest.mark.parametrize("n", ("3", "4"))
def test_cached_spec(cli_repo, n):
    expected = json.loads((s.GOLDEN / "smoke.json").read_text(encoding="utf-8"))
    assert s.smoke(cli_repo, s.cached_args(n)) == expected[n]


def test_replayed_round(cli_repo):
    expected = json.loads((s.GOLDEN / "smoke.json").read_text(encoding="utf-8"))
    assert s.smoke(cli_repo, s.REPLAY_ARGS, replay=True) == expected["replay"]
