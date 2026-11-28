"""Сравнение с эталонами, записанными до рефакторинга."""
import json

import pytest

from agent.judge import sandbox
from agent.config import CHECKER_FILE, GENERATOR_FILE, SPEC_FILE, VALIDATOR_FILE
from agent.problem import artifact_path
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


def test_agent_entrypoint(cli_repo):
    direct = s.cli(cli_repo, "agent.run", "--help")
    short = s.cli(cli_repo, "agent", "--help")
    assert (short.returncode, short.stdout, short.stderr) == (direct.returncode, direct.stdout, direct.stderr)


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


@pytest.mark.parametrize("n", s.TASKS)
def test_cached_spec(cli_repo, n):
    expected = json.loads((s.GOLDEN / "smoke.json").read_text(encoding="utf-8"))
    actual = s.smoke(cli_repo, s.cached_args(n))
    assert actual["returncode"] == 0
    if n in expected:
        assert actual == expected[n]


def test_replayed_round(cli_repo):
    expected = json.loads((s.GOLDEN / "smoke.json").read_text(encoding="utf-8"))
    assert s.smoke(cli_repo, s.REPLAY_ARGS, replay=True) == expected["replay"]


@pytest.mark.parametrize("n", s.TASKS)
def test_migrated_artifacts(cli_repo, n):
    task = cli_repo / "problems" / n
    j = s.judge.Judge(task)
    assert j.validator == artifact_path(task, VALIDATOR_FILE)
    assert bool(j.check) == (n in {"3", "7"})
    assert all(artifact_path(task, name).is_file() for name in (GENERATOR_FILE, SPEC_FILE))


def test_legacy_artifact_reads_and_respec_writes(cli_repo, monkeypatch):
    from agent.agents import spec

    task = cli_repo / "problems" / "4"
    names = (VALIDATOR_FILE, GENERATOR_FILE, SPEC_FILE)
    legacy = {name: artifact_path(task, name).read_bytes() for name in names}
    for name in names:
        artifact_path(task, name).rename(task / name)
    artifact_path(task, SPEC_FILE).parent.rmdir()
    assert spec.build(task)["cached"]
    assert s.judge.Judge(task).validator == task / VALIDATOR_FILE

    answer = "MULTIPLE_ANSWERS: no\n" + "".join(
        f"```python {name}\n{legacy[name].decode('utf-8')}```\n"
        for name in (VALIDATOR_FILE, GENERATOR_FILE)
    )
    monkeypatch.setattr(s.llm, "ask", lambda *args, **kw: (answer, {"total_tokens": 13}))
    built = spec.build(task, force=True)
    assert built["validator"] and built["gen"] and not built["cached"]
    assert spec.build(task)["cached"]
    assert s.judge.Judge(task).validator == artifact_path(task, VALIDATOR_FILE)
    for name, content in legacy.items():
        assert (task / name).read_bytes() == content
        assert artifact_path(task, name).exists()
    assert not artifact_path(task, CHECKER_FILE).exists()
