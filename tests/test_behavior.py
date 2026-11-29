"""Сравнение с эталонами, записанными до рефакторинга."""
import json
from pathlib import Path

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


def compare_saved(name, actual):
    """Снимок по файлам runs/: каждый прогон агента добавляет новые, поэтому сравниваем только зафиксированные."""
    expected = json.loads((s.GOLDEN / f"{name}.json").read_text(encoding="utf-8"))
    actual = json.loads(json.dumps(actual, ensure_ascii=False))
    assert expected.keys() <= actual.keys(), sorted(expected.keys() - actual.keys())[:5]
    assert {key: actual[key] for key in expected} == expected


def test_parse_saved_answers():
    compare_saved("answers", s.parsed_answers())


def test_prepare_saved_generators():
    compare_saved("generator_prep", s.generator_prep())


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


def test_mutation_wrapper(tmp_path):
    """Мутант детерминирован по seed, сохраняет всё, кроме чисел, и меняет не больше трёх чисел базового теста."""
    import re
    import subprocess
    import sys

    from agent.services.mutator import mutation_generator

    base = tmp_path / "base.py"
    base.write_text("import sys\nb = int(sys.argv[1])\nprint(5, 10)\nprint(*range(b, b + 5))\n")
    wrapper = tmp_path / "mut.py"
    wrapper.write_text(mutation_generator(base, per_base=4))

    def numbers(seed):
        o = subprocess.run([sys.executable, str(wrapper), str(seed)], capture_output=True, text=True,
                           check=True).stdout
        assert re.sub(r"-?\d+", "#", o) == "# #\n# # # # #\n"
        return re.findall(r"-?\d+", o)

    assert numbers(3) == numbers(3)
    for seeds, b in ((range(1, 5), 1), (range(5, 9), 2)):  # seed 1–4 мутируют базовый тест 1, seed 5–8 тест 2
        expected = ["5", "10", *map(str, range(b, b + 5))]
        mutants = [numbers(seed) for seed in seeds]
        assert all(sum(x != y for x, y in zip(m, expected)) <= 3 for m in mutants)
        assert any(m != expected for m in mutants)


def test_mutate_phase(cli_repo):
    """Фаза мутаций идёт без LLM, пишет событие mutate и с --no-save не трогает found/."""
    before = {p: p.read_bytes() for p in (cli_repo / "problems").glob("*/found/*")}
    actual = s.smoke(cli_repo, ["--tasks", "4", "--rounds", "0", "--no-save", "--no-stress", "--retry-found",
                                   "--mutate-time", "5"])
    assert actual["returncode"] == 0
    assert [e["kind"] for e in actual["events"]] == ["config", "spec", "mutate", "summary"]
    assert before == {p: p.read_bytes() for p in (cli_repo / "problems").glob("*/found/*")}


def test_round_mutates_around_hypothesis(cli_repo, monkeypatch):
    """Генератор гипотезы печатает один валидный тест и не ломает цель: раунд гоняет мутанты вокруг него."""
    from agent import run

    answers = {
        "analyst": "### Гипотеза 1\nclass: logic\ntype: WA\ntrigger: малые веса\nmechanism: ошибка в dp\n"
                   "construction: N = 3, веса и стоимости до 10\ncost: неприменимо\n",
        "writer": "```python\nprint(3, 10)\nprint(1, 2, 3)\nprint(4, 5, 6)\n```\n",
    }
    monkeypatch.setattr(s.llm, "ask", lambda messages, *, max_tokens, tag, **kw:
                        (answers[tag.split()[0]], {"total_tokens": 7, "finish": "stop"}))
    monkeypatch.chdir(cli_repo)
    assert run.main(["--pairs", "4-5", "--retry-found", "--rounds", "1", "--hyp", "1", "--no-stress", "--no-save",
                     "--no-repair", "--mutate-time", "1", "--time", "5", "--tests", "20"]) == 0
    log, = (cli_repo / "runs").glob("agent-*/log.jsonl")
    rounds = [e for e in map(json.loads, log.read_text(encoding="utf-8").splitlines()) if e["kind"] == "round"]
    results = rounds[0]["results"]
    assert [r["cls"] for r in results] == ["logic", "mutate"]
    assert results[0]["tests"] == 1 and results[1]["tests"] > 1
    valid = results[1]["tests"] - results[1]["verdicts"].get("INVALID", 0) - results[1]["verdicts"].get("BAD_TEST", 0)
    assert results[0]["mutated"] == valid  # Аналитик и agent.report видят одинаковый статус гипотезы
    from agent import report
    outcome = report.agent_run(log, cli_repo / "problems")["outcomes"]
    assert outcome == ({"ВЗЛОМ": 1} if "5" in results[1]["hacked"] else {"ОПРОВЕРГНУТА": 1})


def test_token_budget_waits_for_reservations():
    """Пара не получает «общий бюджет», пока чужие резервы ещё могут вернуться; отказ, только когда ждать нечего."""
    import threading

    from agent.services.planner import TokenBudget

    b = TokenBudget(100)
    assert b.reserve(60)
    got = []
    waiter = threading.Thread(target=lambda: got.append(b.reserve(60)))
    waiter.start()
    waiter.join(0.2)
    assert waiter.is_alive() and not got   # ждёт, а не отказывает
    b.settle(60, 10)                       # первый шаг потратил 10 вместо 60
    waiter.join(2)
    assert got == [True] and b.total_tokens == 10 and b.reserved_tokens == 60
    b.settle(60, 50)
    assert not b.reserve(60)               # 60 потрачено, чужих резервов нет: честный отказ
    assert TokenBudget(0).reserve(10**9)   # 0 = без ограничения


def test_report_attributes_hacks(tmp_path):
    """Сводка приписывает взлом первому приёму, который его нашёл, и считает исходы гипотез без мутаций."""
    from agent import report

    def result(cls, hacked=(), tests=5, verdicts=None, via=""):
        return {"cls": cls, "type": "WA", "trigger": "t", "tests": tests, "dups": 0, "gen_errors": 0, "gen_error": "",
                "verdicts": verdicts or {"OK": tests}, "hacked": {k: {"verdict": "WA"} for k in hacked},
                "invalid_why": "", "bad_why": "", "sample_ok": "", "via": via}

    events = [
        {"kind": "config", "tasks": ["4"], "pairs": [], "rounds": 1, "hyp": 2, "retry_found": True},
        {"kind": "spec", "task": "4", "tokens": 0},
        {"kind": "stress", "task": "4", "result": result("stress", hacked=["1", "2"])},
        {"kind": "mutate", "task": "4", "result": result("mutate", hacked=["2", "3"])},
        {"kind": "round", "task": "4", "k": "4", "mode": "analyst+writer", "results": [
            result("logic", tests=3, verdicts={"INVALID": 3}, via="writer"),
            result("logic", tests=1, via="writer"),
            result("mutate", hacked=["4"], via="around")]},
        {"kind": "summary", "total_tokens": 9000, "minutes": 1.5, "status": {}},
    ]
    run_dir = tmp_path / "agent-x"
    run_dir.mkdir()
    (run_dir / "log.jsonl").write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in events))
    r = report.agent_run(run_dir / "log.jsonl", s.ROOT / "problems")
    assert r["source"] == {"4-1": "stress", "4-2": "stress", "4-3": "mutate", "4-4": "around"}
    assert len(r["pairs"]) == 5 and r["tokens"] == 9000
    assert r["outcomes"] == {"НЕДОПУСТИМА": 1, "ВЗЛОМ": 1}  # взлом мутантами вокруг гипотезы засчитан гипотезе
    assert "| 4/5 | 2 | 1 |" in report.table([r])


def test_submitter_sends_only_new_valid_tests(cli_repo, tmp_path):
    """Отправляются кандидаты, прошедшие validator; засчитанные и уже отправленные повторно не уходят."""
    import shlex
    import sys

    from agent.services import manifest
    from agent.submit import Submitter

    sink = tmp_path / "sent.txt"
    script = f"import sys, zipfile; open({str(sink)!r}, 'a').write(' '.join(zipfile.ZipFile(sys.argv[1]).namelist()) + chr(10))"
    command = f"{shlex.quote(sys.executable)} -c {shlex.quote(script)} {{zip}}"
    problems = cli_repo / "problems"
    sub = Submitter(command, problems, tmp_path / "run", log=lambda *a, **k: None)
    first = sub.submit("после фазы 0")
    statuses = manifest.load(problems)
    expected = sorted(n for n, st in statuses.items() if st == "candidate" and (problems / n.split("-")[0] / "found" / n).exists()
                      and n != "9-3.in")  # пустой 9-3.in validator не пропускает
    assert first["returncode"] == 0 and sorted(sink.read_text().split()) == expected
    assert sub.submit("после раунда 1") is None


def test_final_tasks_keep_separate_memory_and_submissions(cli_repo, tmp_path, monkeypatch):
    """Задачи финала в своей папке: память раундов не смешивается с онлайн-задачами тех же номеров."""
    import shutil

    from agent import config
    from agent.submit import Submitter

    monkeypatch.chdir(cli_repo)
    assert config.memory_dir(Path("problems")) == config.MEMORY_DIR
    final = cli_repo / "final"
    final.mkdir()
    shutil.copytree(cli_repo / "problems" / "4", final / "4")
    assert config.memory_dir(Path("final")) == config.RUNS_DIR / "memory-final"
    s.smoke(cli_repo, ["--problems", "final", "--tasks", "4", "--rounds", "0", "--no-save", "--stress-time", "1",
                       "--mutate-time", "1", "--retry-found"])
    assert (cli_repo / "runs" / "memory-final" / "4-stress.json").exists()
    assert not (cli_repo / "runs" / "memory").exists()
    sent = Submitter("true {zip}", cli_repo / "problems", tmp_path, log=lambda *a, **k: None, tasks=["4"])
    assert sent.submit("x") is None  # у задачи 4 все тесты засчитаны: отправлять нечего


def test_spec_generator_tolerates_a_few_bad_seeds(cli_repo):
    """Один упавший seed из 30 не выкидывает генератор; систематически падающий выкидывает."""
    from agent.problem import artifact_path
    from agent.services.spec_check import check_gen

    task = cli_repo / "problems" / "4"
    validator = artifact_path(task, "validator.py").read_text(encoding="utf-8")
    gen = ("import random, sys\ns = int(sys.argv[1])\nif s in BAD: raise ValueError('empty range in randint(2, 1)')\n"
           "r = random.Random(s); n = r.randint(1, 5)\nprint(n, r.randint(1, 50))\n"
           "print(*[r.randint(1, 20) for _ in range(n)])\nprint(*[r.randint(1, 20) for _ in range(n)])\n")
    problems, notes, checker = check_gen(task, gen.replace("BAD", "{28}"), validator)
    assert problems == [] and checker == [] and "seed 28" in notes[0]
    problems, notes, _ = check_gen(task, gen.replace("BAD", "set(range(3, 31, 3))"), validator)
    assert problems == [] and notes  # 10 плохих seed из 30: генератор годен, замечание уходит модели
    problems, _, _ = check_gen(task, gen.replace("BAD", "set(range(1, 31))"), validator)
    assert problems and "seed 1" in problems[0]


def test_invented_input_size_limit_is_ignored(tmp_path):
    """Валидатор от модели ограничил вход 1 МБ, которого в условии нет: проверка размера убирается, остальные живы."""
    from agent.judge.core import strip_size_checks, task_validator, validate_input

    code = ("import sys\ndata = sys.stdin.read()\nencoded = data.encode()\n"
            "if len(encoded) > 1024 * 1024:\n    sys.exit('input too large')\n"
            "if len(data) == 0:\n    sys.exit('empty')\n"
            "n = int(data.split()[0])\nif not 1 <= n <= 10**6:\n    sys.exit('N out of range')\n")
    stripped = strip_size_checks(code)
    assert stripped and "1024 * 1024" not in stripped and "'empty'" in stripped
    task = tmp_path / "1"
    (task / "artifacts").mkdir(parents=True)
    (task / "statement.md").write_text("Лимиты: 2 секунды CPU, 256 МиБ памяти.\n\nN до 10^6.\n", encoding="utf-8")
    (task / "artifacts" / "validator.py").write_text(code, encoding="utf-8")
    validator = task_validator(task)
    assert validator.name == "validator.nosize.py"
    big = "1000000\n" + "1 " * 1_000_000 + "\n"
    assert validate_input(big, None, validator)[0] is True
    assert validate_input("0\n", None, validator)[0] is False


def test_checker_repair_replaces_broken_checker(cli_repo):
    """Checker отверг вывод эталона: ремонт принимается, только если новый принимает эталон на этих тестах."""
    import json as _json
    from agent.agents import spec
    from agent.judge import Judge

    task = cli_repo / "problems" / "7"
    path = artifact_path(task, CHECKER_FILE)
    good = path.read_text(encoding="utf-8")
    path.write_text("def check(inp, out, ref):\n    return len(out) > 10**9\n", encoding="utf-8")
    j = Judge(task)
    inp = (task / "statement.md").read_text(encoding="utf-8")
    from agent.problem import examples
    sample = examples(inp)[0][0]
    assert all(v.verdict == "CHECKER_ERROR" for v in j.judge(sample).values())
    assert j.checker_failures
    code, _ = s.invoke(spec.repair_checker, f"### checker.py\n```python\n{good}\n```", task, j.checker_failures,
                       lambda *a, **k: None)
    assert code and path.read_text(encoding="utf-8") == code
    assert _json.loads(artifact_path(task, SPEC_FILE).read_text())["checker_rev"] == 1
    j.reload_checker()
    assert j.checker_rev == 1 and not j.checker_failures
    assert all(v.verdict != "CHECKER_ERROR" for v in j.judge(sample).values())


def test_writer_sees_input_format_from_example(cli_repo):
    """Writer не видит примеров целиком, но видит первый вход как образец формата."""
    from agent.agents.context import generator_context
    from agent.problem import examples, statement

    j = s.judge.Judge(cli_repo / "problems" / "4")
    text = generator_context(j)["statement"]
    first = examples(statement(j.task))[0][0]
    assert "## Точный формат входа на примере из условия" in text and first in text
    assert "**Вывод**" not in text  # выводы примеров по-прежнему не показываем


def test_validator_timeout_means_unverified(tmp_path, monkeypatch):
    """Валидатор, который не успел, не превращает вход в INVALID: вход считается непроверенным."""
    from agent.judge import core

    slow = tmp_path / "validator.py"
    slow.write_text("import time\ntime.sleep(5)\n")
    monkeypatch.setattr(core, "VALIDATOR_TIMEOUT", 0.5)
    ok, why = core.validate_input("1\n", None, slow)
    assert ok is None and "не проверен" in why


def test_eof_only_runtime_error_is_not_a_hack(tmp_path):
    """RE от EOFError, который исчезает, если в конце входа есть пустая строка, — не взлом (финал, задача 1)."""
    import shutil

    from agent.judge import Judge

    src = s.ROOT / "problems2" / "1"
    task = tmp_path / "1"
    task.mkdir()
    for name in ("statement.md", "1-correct.py", "1-2.py"):
        shutil.copy(src / name, task / name)
    (task / "1-1.py").write_text("n = int(input())\nprint(1 // n)\n")  # падает при N = 0 по-настоящему
    j = Judge(task)
    verdicts = j.judge("0\n")
    assert verdicts["2"].verdict == "UNSURE" and "пустой строки" in verdicts["2"].why
    assert verdicts["1"].verdict == "RE"
    assert j.judge("5\n1 5 2 4 3\n")["2"].verdict == "OK"


def test_verdicts_cli_respects_problems_dir(cli_repo, monkeypatch):
    """Вердикты финала пишутся в его папку, а не в problems/ онлайн-этапа."""
    import shutil

    from agent import verdicts

    monkeypatch.chdir(cli_repo)
    shutil.copytree(cli_repo / "problems" / "4", cli_repo / "final" / "4")
    online = (cli_repo / "problems" / "submission.json").read_bytes()
    assert verdicts.main(["--problems", "final", "fail", "4-2"]) == 0
    assert (cli_repo / "problems" / "submission.json").read_bytes() == online
    assert (cli_repo / "final" / "4" / "found" / "4-2.in.fail").exists()
    assert json.loads((cli_repo / "final" / "submission.json").read_text())["tests"]["4-2.in"] == "rejected"


def test_canonical_test_and_checker_layouts(tmp_path):
    """Лишняя пустая строка в конце = «Некорректный тест» (3-4, 3-5); checker по строкам не должен ронять WA задачи."""
    from agent.judge import canonical_test
    from agent.judge.core import reflow

    assert canonical_test("4 1\n1 5 2 3 B  \n\n\n") == "4 1\n1 5 2 3 B\n"
    assert canonical_test("0\n") == "0\n"
    assert reflow("YES\n2\n1 2\n", 1) == "YES\n2\n1\n2\n"
    assert reflow("YES\n2\n1\n2\n", 2) == "YES 2 1 2\n"
