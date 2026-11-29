"""Оркестрация Spec, стресса и раундов по задачам, учёт результатов и CLI.

В раунде роутер выбирает параметры прогона по классу гипотезы.
Последовательность запросов и проверок задана в strategies/targeted.py.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agent import config, llm
from agent.agents import spec
from agent.config import Config
from agent.judge import Judge
from agent.logger import Logger
from agent.problem import readable_artifact, task_dirs
from agent.reporting import format_table
from agent.services import manifest
from agent.services.found import recheck_found
from agent.services.memory import load_mem, save_mem
from agent.services.planner import TokenBudget
from agent.strategies.mutate import mutate
from agent.strategies.stress import stress
from agent.strategies.targeted import round_
from agent.submit import Submitter


class Agent:
    def __init__(self, a):
        self.a = a
        self.cfg = Config(cot=not a.no_cot, experts=not a.no_experts, oneshot=a.oneshot, n_hyp=a.hyp,
                          max_tests=a.tests, time_budget=a.time, workers=a.workers,
                          save=not a.no_save, force_save=a.retry_found, cross=not a.no_cross,
                          critic=a.critic, repair=not a.no_repair, repair_limit=a.repair_limit,
                          mutate=not a.no_mutate)
        self.submission = manifest.CandidateManifest(a.problems)
        self.rundir = config.RUNS_DIR / f"agent-{time.strftime('%Y%m%d-%H%M%S')}"
        self.rundir.mkdir(parents=True)
        self.log = Logger((self.rundir / config.RUN_LOG).open("w"), flush=True)
        self.stop = threading.Event()        # квота кончилась
        self.judges: dict[str, Judge] = {}
        self.broken: dict[str, set] = {}
        self.locks: dict[str, threading.Lock] = {}
        self.trust_wa: dict[str, bool] = {}
        self.overwrite_found: dict[str, set[str]] = {}
        self.fresh_memory: set[tuple[str, str]] = set()
        self.tokens: dict[str, int] = {}
        self.token_budget = TokenBudget(a.total_budget)
        self.status: dict[tuple[str, str], str] = {}
        self.stats: dict[str, list[int]] = {}  # класс гипотезы -> [проверено, взломало цель]
        self.checker_errors: dict[str, int] = {}  # задача -> сколько раз checker отверг вывод эталона
        self.submitter = (Submitter(config.submit_command(), a.problems, self.rundir, self.log, tasks=a.tasks)
                          if a.submit else None)
        self.memory_dir = config.memory_dir(a.problems)


    def wanted(self, n: str, k: str) -> bool:
        """Пара входит в --pairs (без --pairs входят все)."""
        return not self.a.pairs or f"{n}-{k}" in self.a.pairs

    def mark(self, n: str, before: set, attacker: str | None, how: dict) -> None:
        for x in self.broken[n] - before:
            if not self.wanted(n, x):
                continue
            v = how.get(x, "HACK")
            self.status[(n, x)] = v if attacker in (None, x) else v + "*"

    # ---------- фаза 0
    def prepare(self, task: Path) -> None:
        n, a = task.name, self.a
        spec_reserve = 0 if readable_artifact(task, config.SPEC_FILE).exists() and not a.respec else a.spec_reserve
        if spec_reserve and not self.token_budget.reserve(spec_reserve):
            self.log(f"[{n}] общий бюджет не оставляет резерва на Spec-фазу")
            self.log.event(kind="global_budget", task=n, phase="spec")
            return
        try:
            sp = spec.build(task, force=a.respec, log=self.log)
        except llm.QuotaError as e:
            self.token_budget.settle(spec_reserve, 0)
            self.log(f"[{n}] квота исчерпана на spec: {e}")
            self.stop.set()
            return
        except Exception as e:  # noqa: BLE001
            self.token_budget.settle(spec_reserve, 0)
            self.log(f"[{n}] Spec-фаза завершилась ошибкой: {type(e).__name__}: {e}")
            self.log.event(kind="spec_error", task=n, error=f"{type(e).__name__}: {e}"[:500])
            return
        self.token_budget.settle(spec_reserve, sp["tokens"])
        self.tokens[n] = sp["tokens"]
        self.log.event(kind="spec", task=n, **sp)
        try:
            j = Judge(task)
        except Exception as e:  # noqa: BLE001
            self.log(f"[{n}] судья не поднялся (эталон не собрался?): {e}")
            self.log.event(kind="judge_error", task=n, error=str(e)[:500])
            return
        self.judges[n], self.locks[n] = j, threading.Lock()
        self.trust_wa[n] = not sp["multi"] or sp["checker"]
        broken = self.broken[n] = set()
        targets = [k for k in j.wrong if self.wanted(n, k)]
        self.overwrite_found[n] = set(targets) if a.retry_found else set()
        if a.fresh_memory:  # старые логи остаются, но рассуждение LLM по этим парам начинается заново
            self.fresh_memory.update((n, k) for k in targets)
        recheck_found(j, targets, self.submission, retry_found=a.retry_found, broken=broken,
                      fresh_memory=self.fresh_memory, overwrite_found=self.overwrite_found[n],
                      status_by_pair=self.status, log=self.log)
        for k in j.broken:
            if not self.wanted(n, k):
                continue
            self.status[(n, k)] = "CE"
        if not a.no_stress:
            self.free_phase(n, "stress", lambda first: stress(
                j, broken, self.rundir / f"{n}-stress", tests=a.stress_tests, time_budget=a.stress_time,
                workers=a.workers, save=not a.no_save, trust_wa=self.trust_wa[n],
                force_save=self.overwrite_found[n], targets=targets, first_seed=first, log=self.log))
        if not a.no_mutate:
            self.free_phase(n, "mutate", lambda first: mutate(
                j, broken, self.rundir / f"{n}-mutate", tests=config.MUTATE_TESTS, time_budget=a.mutate_time,
                workers=a.workers, save=not a.no_save, trust_wa=self.trust_wa[n],
                force_save=self.overwrite_found[n], targets=targets, first_seed=first, log=self.log))

    def free_phase(self, n: str, kind: str, search) -> None:
        """Учёт бесплатной фазы (стресс, мутации): seed между запусками, checker, лог, манифест, статусы."""
        st = load_mem(f"{n}-{kind}", self.memory_dir)
        before = set(self.broken[n])
        r = search(st.get("seeds", 0) + 1)
        if r:
            if r.verdicts.get("CHECKER_ERROR"):
                self.checker_errors[n] = self.checker_errors.get(n, 0) + r.verdicts["CHECKER_ERROR"]
                self.trust_wa[n] = False  # checker ошибается: дальше в этом запуске берём только RE/TLE
            save_mem(f"{n}-{kind}", {"seeds": st.get("seeds", 0) + r.tests + r.dups + r.gen_errors}, self.memory_dir)
            self.log.event(kind=kind, task=n, result=r.__dict__)
            self.submission.record_hacks(n, r.hacked)
            self.mark(n, before, None, {x: d["verdict"] for x, d in r.hacked.items()})

    # ---------- раунды
    def attack_task(self, n: str, rnd: int) -> None:
        j, a = self.judges[n], self.a
        for k in j.wrong:
            if not self.wanted(n, k):
                continue
            if self.stop.is_set():
                return
            if k in self.broken[n]:
                continue
            pair = (n, k)
            if pair in self.fresh_memory:
                # Прошлые рассуждения привели к отвергнутому тесту (или просили --retry-found / --fresh-memory):
                # начинаем с чистой памятью, иначе старый счётчик раундов не даст атаковать.
                self.fresh_memory.remove(pair)
                mem = {}
            else:
                mem = load_mem(f"{n}-{k}", self.memory_dir)
            done = mem.get("rounds", 0)
            if done >= a.rounds:
                self.status.setdefault((n, k), f"r{done}/лимит")
                continue
            if done >= rnd:  # этот раунд уже сделан в прошлом запуске
                continue
            if self.tokens[n] >= a.budget:
                self.status[(n, k)] = "бюджет"
                continue
            before = set(self.broken[n])
            memory = mem.get("memory", [])
            if any(item.get("verdicts", {}).get("CHECKER_ERROR", 0) for item in memory):
                self.trust_wa[n] = False
            if not self.token_budget.reserve(a.round_reserve):
                self.status[(n, k)] = "общий бюджет"
                self.log.event(kind="global_budget", task=n, k=k, phase="round")
                continue
            try:
                targets = [x for x in j.wrong if x != k and self.wanted(n, x)]
                rec = round_(j, k, done + 1, memory, self.broken[n], self.rundir / f"{n}-{k}", self.cfg,
                                    self.trust_wa[n], self.locks[n], others=targets,
                                    force_save=self.overwrite_found[n], log=self.log)
            except llm.QuotaError as e:
                self.token_budget.settle(a.round_reserve, 0)
                self.log(f"[{n}-{k}] квота исчерпана: {e}")
                self.log.event(kind="quota", task=n, k=k)
                self.stop.set()
                return
            except Exception as e:  # noqa: BLE001
                self.token_budget.settle(a.round_reserve, 0)
                self.status[(n, k)] = "ошибка"
                self.log(f"[{n}-{k}] раунд завершился ошибкой: {type(e).__name__}: {e}")
                self.log.event(kind="round_error", task=n, k=k, error=f"{type(e).__name__}: {e}"[:500])
                continue
            self.token_budget.settle(a.round_reserve, rec["tokens"])
            self.tokens[n] += rec["tokens"]
            save_mem(f"{n}-{k}", {"rounds": done + 1, "memory": memory,
                                  "tokens": mem.get("tokens", 0) + rec["tokens"]}, self.memory_dir)
            self.log.event(kind="round", **rec)
            for result in rec["results"]:
                self.submission.record_hacks(n, result["hacked"])
            for r in rec["results"]:
                if r["verdicts"].get("CHECKER_ERROR"):
                    self.checker_errors[n] = self.checker_errors.get(n, 0) + r["verdicts"]["CHECKER_ERROR"]
                    self.trust_wa[n] = False
                s = self.stats.setdefault(r["cls"], [0, 0])
                s[0] += 1
                s[1] += k in r["hacked"]
            how = {x: d["verdict"] for r in rec["results"] for x, d in r["hacked"].items()}
            self.mark(n, before, k, how)
            if k not in self.broken[n]:
                self.status[(n, k)] = f"r{done + 1}"

    def table(self, title: str) -> None:
        self.log(format_table(title, self.judges, self.status, self.broken, self.wanted,
                              self.token_budget.total_tokens, self.a.total_budget))
        if self.submitter:  # сдаём сразу: при равенстве баллов выше тот, чей последний взлом раньше
            try:
                sent = self.submitter.submit(title)
            except ValueError as e:
                self.log(f"Отправка {title} не собрана: {e}")
                sent = {"label": title, "error": str(e)}
            if sent:
                self.log.event(kind="submit", **sent)

    def run(self) -> int:
        a = self.a
        t0 = time.time()
        self.log.event(kind="config", **{k: (str(v) if isinstance(v, Path) else sorted(v) if isinstance(v, set) else v)
                                     for k, v in vars(a).items()})
        tasks = task_dirs(a.problems, a.tasks)
        with ThreadPoolExecutor(a.parallel) as ex:
            list(ex.map(self.prepare, tasks))
            self.table("после фазы 0 (spec + стресс + мутации)")
            for rnd in range(1, a.rounds + 1):
                if self.stop.is_set():
                    break
                list(ex.map(lambda n: self.attack_task(n, rnd), list(self.judges)))
                self.table(f"после раунда {rnd}")
        self.log(f"Классы гипотез [проверено, взломало цель]: {self.stats}")
        for n, c in sorted(self.checker_errors.items()):
            self.log(f"ВНИМАНИЕ [{n}]: checker {c} раз отверг вывод правильного решения, он ошибается. WA этой задачи "
                     f"проверь вердиктом системы; стоит перегенерировать: --tasks {n} --respec")
        self.log(f"Время {round((time.time() - t0) / 60, 1)} мин. Лог: {self.rundir}/{config.RUN_LOG}. "
                 f"Сдать: python -m agent.pack и загрузить submit.zip")
        self.log.event(kind="summary", tokens=self.tokens, total_tokens=self.token_budget.total_tokens,
                       stats=self.stats, quota_hit=self.stop.is_set(), checker_errors=self.checker_errors,
                       minutes=round((time.time() - t0) / 60, 1),
                       status={f"{n}-{k}": v for (n, k), v in self.status.items()})
        if self.stop.is_set():
            self.log("Квота кончилась. Всё найденное сохранено. "
                     "Запусти ту же команду позже: продолжит с того же места.")
            return 2
        return 0


def main(argv=None, *, prog=None) -> int:
    ap = argparse.ArgumentParser(prog=prog, description="Агент для поиска контртестов")
    ap.add_argument("--problems", type=Path, default=config.PROBLEMS_DIR)
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    ap.add_argument("--pairs", nargs="+", metavar="N-K",
                    help="атаковать только пары вида 1-5 3-2; без --tasks задачи выводятся из пар")
    ap.add_argument("--retry-found", action="store_true",
                    help="повторно атаковать и accepted-тесты; rejected/unknown всегда считаются нерешёнными")
    ap.add_argument("--fresh-memory", action="store_true",
                    help="начать LLM-рассуждение по выбранным парам заново, не удаляя старые логи")
    ap.add_argument("--rounds", type=int, default=config.DEFAULT_ROUNDS,
                    help="раундов на пару (суммарно по всем запускам)")
    ap.add_argument("--hyp", type=int, default=config.DEFAULT_HYPOTHESES,
                    help="гипотез за раунд (для экономного прогона: 1)")
    ap.add_argument("--tests", type=int, default=config.DEFAULT_TESTS, help="seed на гипотезу")
    ap.add_argument("--time", type=float, default=config.DEFAULT_TEST_TIME, help="секунд на гипотезу")
    ap.add_argument("--stress-tests", type=int, default=config.DEFAULT_STRESS_TESTS)
    ap.add_argument("--stress-time", type=float, default=config.DEFAULT_STRESS_TIME, help="секунд стресса на задачу")
    ap.add_argument("--budget", type=int, default=config.DEFAULT_TASK_BUDGET, help="токенов на задачу за запуск")
    ap.add_argument("--total-budget", type=int, default=config.DEFAULT_TOTAL_BUDGET,
                    help="общий токенный бюджет текущего запуска (0 = без ограничения; по умолчанию 80 000)")
    ap.add_argument("--round-reserve", type=int, default=config.ROUND_TOKEN_RESERVE,
                    help="консервативный резерв токенов на один LLM-раунд")
    ap.add_argument("--spec-reserve", type=int, default=config.SPEC_TOKEN_RESERVE,
                    help="консервативный резерв токенов на одну некэшированную Spec-фазу")
    ap.add_argument("--parallel", type=int, default=config.DEFAULT_PARALLEL, help="задач одновременно")
    ap.add_argument("-j", "--workers", type=int, default=config.DEFAULT_WORKERS,
                    help="потоков на прогон тестов (0 = ядра / число задач)")
    ap.add_argument("--no-stress", action="store_true")
    ap.add_argument("--no-mutate", action="store_true",
                    help="без мутаций тестов: ни после стресса, ни вокруг генераторов гипотез")
    ap.add_argument("--mutate-time", type=float, default=config.DEFAULT_MUTATE_TIME,
                    help="секунд мутаций на задачу после стресса")
    ap.add_argument("--no-cot", action="store_true")
    ap.add_argument("--no-experts", action="store_true")
    critic_group = ap.add_mutually_exclusive_group()
    critic_group.add_argument("--critic", action="store_true",
                              help="добавить проверку гипотез отдельным LLM-запросом (дороже)")
    critic_group.add_argument("--no-critic", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--no-repair", action="store_true", help="не чинить генераторы по ошибке или слабому TLE")
    ap.add_argument("--repair-limit", type=int, default=config.DEFAULT_REPAIR_LIMIT,
                    help="максимум LLM-ремонтов генератора в одном раунде (по умолчанию 1)")
    ap.add_argument("--oneshot", action="store_true", help="Аналитик и Writer одним запросом")
    ap.add_argument("--respec", action="store_true", help="перегенерировать validator/gen/checker")
    ap.add_argument("--no-cross", action="store_true", help="не проверять тесты на других решениях задачи")
    ap.add_argument("--no-save", action="store_true", help="не писать в found/")
    ap.add_argument("--submit", action="store_true",
                    help="отправлять новые тесты после фазы 0 и каждого раунда командой из SUBMIT_CMD")
    a = ap.parse_args(argv)
    if any(x < 0 for x in (a.budget, a.total_budget, a.round_reserve, a.spec_reserve, a.repair_limit)):
        ap.error("токенные бюджеты и резервы не могут быть отрицательными")
    if a.submit and not config.submit_command():
        ap.error("--submit требует SUBMIT_CMD, например SUBMIT_CMD='python client.py submit {zip}'")
    if a.pairs:
        bad = [p for p in a.pairs if not re.fullmatch(r"\d+-\d+", p)]
        if bad:
            ap.error(f"неверный формат пары: {' '.join(bad)} (нужно N-K, например 3-2)")
        a.pairs = set(a.pairs)
        pair_tasks = sorted({p.split("-", 1)[0] for p in a.pairs}, key=int)
        if a.tasks:
            absent = sorted({p.split("-", 1)[0] for p in a.pairs} - set(a.tasks), key=int)
            if absent:
                ap.error(f"пары вне --tasks: {', '.join(absent)}")
        else:
            a.tasks = pair_tasks
    else:
        a.pairs = set()
    if a.workers <= 0:  # ядра делим между одновременно идущими задачами
        n_tasks = len(task_dirs(a.problems, a.tasks)) or 1
        cores = os.cpu_count() or config.FALLBACK_CPU_COUNT
        a.workers = max(config.MIN_TEST_WORKERS, cores // min(a.parallel, n_tasks))
    try:
        manifest.load(a.problems)
    except ValueError as e:  # битый problems/submission.json: падаем до того, как потратить токены
        ap.error(str(e))
    return Agent(a).run()


if __name__ == "__main__":
    sys.exit(main())
