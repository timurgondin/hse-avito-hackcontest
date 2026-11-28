"""Агент целиком, одна команда:

    python -m agent.run                        # все задачи из problems/
    python -m agent.run --tasks 4 7            # только задачи 4 и 7
    python -m agent.run --rounds 5             # больше раундов (считается суммарно по всем запускам)

Флаги для экспериментов (выключают приёмы по одному):
    --no-stress   без фазы 0          --no-cot      без рассуждений Аналитика
    --no-experts  Writer без приёмов экспертов    --critic    дополнительная проверка гипотез вторым LLM-шагом
    --no-repair   не чинить генератор по телеметрии    --oneshot Аналитик и Writer одним запросом
    --rounds 1    без обратной связи (Reflexion)

Фазы (обход «вширь», чтобы дешёвые взломы появлялись раньше):
  0. на каждую задачу: Spec-агент (validator, gen, checker; кэш в problems/N/), перепроверка found/,
     стресс генератором gen.py против всех решений, 0 токенов
  1..R. раунд r для каждой невзломанной пары всех задач: Аналитик → Writer → судья →
     при необходимости один ремонт генератора по телеметрии → память. `--critic` добавляет проверку гипотез.
Задачи обрабатываются параллельно (--parallel), пары внутри задачи по очереди.
Память раундов: runs/memory/N-K.json. После остановки по квоте повторный запуск продолжит с того же места.
Лог: runs/agent-<время>/log.jsonl, ответы модели и генераторы в папках пар.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agent import attack, llm, manifest, spec
from agent.judge import Judge

MEMORY_DIR = Path("runs") / "memory"
# Резерв токенов перед LLM-шагом (вход + выход) с запасом: параллельные задачи не должны вместе перескочить
# часовую квоту, пока ни одна ещё не отчиталась о расходе.
ROUND_TOKEN_RESERVE = 18_000
SPEC_TOKEN_RESERVE = 25_000
DEFAULT_TOTAL_BUDGET = 80_000


def task_dirs(root: Path, only: list[str] | None) -> list[Path]:
    ds = [d for d in root.iterdir() if (d / "statement.md").exists() and (not only or d.name in only)]
    return sorted(ds, key=lambda d: (not d.name.isdigit(), int(d.name) if d.name.isdigit() else 0, d.name))


def load_mem(name: str) -> dict:
    f = MEMORY_DIR / f"{name}.json"
    return json.loads(f.read_text()) if f.exists() else {}


def save_mem(name: str, data: dict) -> None:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    (MEMORY_DIR / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))


class Agent:
    def __init__(self, a):
        self.a = a
        self.cfg = attack.Config(cot=not a.no_cot, experts=not a.no_experts, oneshot=a.oneshot, n_hyp=a.hyp,
                                 max_tests=a.tests, time_budget=a.time, workers=a.workers,
                                 save=not a.no_save, force_save=a.retry_found, cross=not a.no_cross,
                                 critic=a.critic, repair=not a.no_repair, repair_limit=a.repair_limit)
        self.submission = manifest.load(a.problems)
        self.manifest_lock = threading.Lock()
        self.rundir = Path("runs") / f"agent-{time.strftime('%Y%m%d-%H%M%S')}"
        self.rundir.mkdir(parents=True)
        self.logf = (self.rundir / "log.jsonl").open("w")
        self.io = threading.Lock()
        self.stop = threading.Event()        # квота кончилась
        self.judges: dict[str, Judge] = {}
        self.broken: dict[str, set] = {}
        self.locks: dict[str, threading.Lock] = {}
        self.trust_wa: dict[str, bool] = {}
        self.overwrite_found: dict[str, set[str]] = {}
        self.fresh_memory: set[tuple[str, str]] = set()
        self.tokens: dict[str, int] = {}
        self.total_tokens = 0
        self.reserved_tokens = 0
        self.token_lock = threading.Lock()
        self.status: dict[tuple[str, str], str] = {}
        self.stats: dict[str, list[int]] = {}  # класс гипотезы -> [проверено, взломало цель]
        self.checker_errors: dict[str, int] = {}  # задача -> сколько раз checker отверг вывод эталона

    def log(self, msg: str) -> None:
        with self.io:
            print(msg, flush=True)

    def event(self, **kw) -> None:
        with self.io:
            self.logf.write(json.dumps({"ts": round(time.time(), 1), **kw}, ensure_ascii=False) + "\n")
            self.logf.flush()

    def wanted(self, n: str, k: str) -> bool:
        """Пара входит в --pairs (без --pairs входят все)."""
        return not self.a.pairs or f"{n}-{k}" in self.a.pairs

    def record_candidate(self, n: str, k: str, saved: str | None) -> None:
        """Новый локальный взлом → candidate (accepted не понижаем)."""
        if not saved:
            return
        name = f"{n}-{k}.in"
        with self.manifest_lock:
            if self.submission.get(name) == "accepted":
                return
            self.submission[name] = "candidate"
            manifest.save(self.submission, self.a.problems)

    def record_hacks(self, n: str, hacked: dict) -> None:
        for k, details in hacked.items():
            self.record_candidate(n, k, details.get("saved"))

    def reserve_tokens(self, amount: int) -> bool:
        """Резервирует токены под LLM-шаг; False, если общий бюджет запуска кончился."""
        if not self.a.total_budget:
            return True
        with self.token_lock:
            if self.total_tokens + self.reserved_tokens + amount > self.a.total_budget:
                return False
            self.reserved_tokens += amount
            return True

    def settle_tokens(self, reserved: int, used: int) -> None:
        with self.token_lock:
            self.reserved_tokens -= reserved
            self.total_tokens += used

    def mark(self, n: str, before: set, attacker: str | None, how: dict) -> None:
        for x in self.broken[n] - before:
            if not self.wanted(n, x):
                continue
            v = how.get(x, "HACK")
            self.status[(n, x)] = v if attacker in (None, x) else v + "*"

    # ---------- фаза 0
    def prepare(self, task: Path) -> None:
        n, a = task.name, self.a
        spec_reserve = 0 if (task / "spec.json").exists() and not a.respec else a.spec_reserve
        if spec_reserve and not self.reserve_tokens(spec_reserve):
            self.log(f"[{n}] общий бюджет не оставляет резерва на Spec-фазу")
            self.event(kind="global_budget", task=n, phase="spec")
            return
        try:
            sp = spec.build(task, force=a.respec, log=self.log)
        except llm.QuotaError as e:
            self.settle_tokens(spec_reserve, 0)
            self.log(f"[{n}] квота исчерпана на spec: {e}")
            self.stop.set()
            return
        except Exception as e:  # noqa: BLE001
            self.settle_tokens(spec_reserve, 0)
            self.log(f"[{n}] Spec-фаза завершилась ошибкой: {type(e).__name__}: {e}")
            self.event(kind="spec_error", task=n, error=f"{type(e).__name__}: {e}"[:500])
            return
        self.settle_tokens(spec_reserve, sp["tokens"])
        self.tokens[n] = sp["tokens"]
        self.event(kind="spec", task=n, **sp)
        try:
            j = Judge(task)
        except Exception as e:  # noqa: BLE001
            self.log(f"[{n}] судья не поднялся (эталон не собрался?): {e}")
            self.event(kind="judge_error", task=n, error=str(e)[:500])
            return
        self.judges[n], self.locks[n] = j, threading.Lock()
        self.trust_wa[n] = not sp["multi"] or sp["checker"]
        broken = self.broken[n] = set()
        targets = [k for k in j.wrong if self.wanted(n, k)]
        self.overwrite_found[n] = set(targets) if a.retry_found else set()
        if a.fresh_memory:  # старые логи остаются, но рассуждение LLM по этим парам начинается заново
            self.fresh_memory.update((n, k) for k in targets)
        for k in targets:
            f = task / "found" / f"{n}-{k}.in"
            status = manifest.status_of(f, self.submission) or "untracked"  # новый тест после отказа = candidate
            # Статусы в problems/submission.json: accepted — засчитан системой, candidate — наш проверенный взлом,
            # ещё не сдан или без вердикта, rejected — система отвергла (тест уже переименован verdicts.py).
            if a.retry_found:
                if f.exists():
                    self.log(f"[{n}-{k}] found/{f.name}: статус {status}, --retry-found: атакуем заново")
                self.fresh_memory.add((n, k))
                continue
            if status == "rejected":
                self.fresh_memory.add((n, k))  # прошлые рассуждения привели к отвергнутому тесту
                if f.exists():
                    self.overwrite_found[n].add(k)
                continue
            if status == "accepted":
                # Вердикт системы главнее нашего судьи: пару не перепроверяем и тест не трогаем.
                broken.add(k)
                self.status[(n, k)] = "было"
                if not f.exists():
                    self.log(f"[{n}-{k}] accepted, но found/{f.name} нет: верни файл, иначе pack его не соберёт")
                continue
            if not f.exists():
                continue
            v = j.judge(f.read_bytes().decode(), [k])[k]
            if v.hack:  # candidate или тест без статуса: закрывает пару, пока система не сказала иначе
                broken.add(k)
                self.status[(n, k)] = "было"
                self.record_candidate(n, k, str(f))
            else:
                f.rename(f.with_name(f.name + ".bad"))
                self.log(f"[{n}] found/{f.name}: теперь {v.verdict} ({v.why[:80]}), переименовал в .bad")
                self.fresh_memory.add((n, k))
        for k in j.broken:
            if not self.wanted(n, k):
                continue
            self.status[(n, k)] = "CE"
        if a.no_stress:
            return
        st = load_mem(f"{n}-stress")
        before = set(broken)
        r = attack.stress(j, broken, self.rundir / f"{n}-stress", tests=a.stress_tests, time_budget=a.stress_time,
                          workers=a.workers, save=not a.no_save, trust_wa=self.trust_wa[n],
                          force_save=self.overwrite_found[n], targets=targets, first_seed=st.get("seeds", 0) + 1,
                          log=self.log)
        if r:
            if r.verdicts.get("CHECKER_ERROR"):
                self.checker_errors[n] = self.checker_errors.get(n, 0) + r.verdicts["CHECKER_ERROR"]
                self.trust_wa[n] = False  # checker ошибается: дальше в этом запуске берём только RE/TLE
            save_mem(f"{n}-stress", {"seeds": st.get("seeds", 0) + r.tests + r.dups + r.gen_errors})
            self.event(kind="stress", task=n, result=r.__dict__)
            self.record_hacks(n, r.hacked)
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
                mem = load_mem(f"{n}-{k}")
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
            if not self.reserve_tokens(a.round_reserve):
                self.status[(n, k)] = "общий бюджет"
                self.event(kind="global_budget", task=n, k=k, phase="round")
                continue
            try:
                targets = [x for x in j.wrong if x != k and self.wanted(n, x)]
                rec = attack.round_(j, k, done + 1, memory, self.broken[n], self.rundir / f"{n}-{k}", self.cfg,
                                    self.trust_wa[n], self.locks[n], others=targets,
                                    force_save=self.overwrite_found[n], log=self.log)
            except llm.QuotaError as e:
                self.settle_tokens(a.round_reserve, 0)
                self.log(f"[{n}-{k}] квота исчерпана: {e}")
                self.event(kind="quota", task=n, k=k)
                self.stop.set()
                return
            except Exception as e:  # noqa: BLE001
                self.settle_tokens(a.round_reserve, 0)
                self.status[(n, k)] = "ошибка"
                self.log(f"[{n}-{k}] раунд завершился ошибкой: {type(e).__name__}: {e}")
                self.event(kind="round_error", task=n, k=k, error=f"{type(e).__name__}: {e}"[:500])
                continue
            self.settle_tokens(a.round_reserve, rec["tokens"])
            self.tokens[n] += rec["tokens"]
            save_mem(f"{n}-{k}", {"rounds": done + 1, "memory": memory,
                                  "tokens": mem.get("tokens", 0) + rec["tokens"]})
            self.event(kind="round", **rec)
            for result in rec["results"]:
                self.record_hacks(n, result["hacked"])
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
        ks = sorted({k for _, k in self.status} | {k for n, j in self.judges.items() for k in j.wrong if self.wanted(n, k)}, key=int)
        lines = [f"\n== {title}", "задача " + "".join(f"{k:>8}" for k in ks)]
        for n in sorted(self.judges, key=lambda s: int(s) if s.isdigit() else 0):
            cells = []
            for k in ks:
                st = self.status.get((n, k), "")
                cells.append(st if st else ("·" if k in self.judges[n].wrong and self.wanted(n, k) else ""))
            lines.append(f"{n:<7}" + "".join(f"{c:>8}" for c in cells))
        broken = sum(len(b) for b in self.broken.values())
        pairs = sum(sum(self.wanted(n, k) for k in j.wrong) + sum(self.wanted(n, k) for k in j.broken)
                    for n, j in self.judges.items())
        budget = f" / {a.total_budget}" if (a := self.a).total_budget else ""
        lines.append(f"взломано {broken}/{pairs}; токенов {self.total_tokens}{budget}. "
                     f"WA/RE/TLE = найдено сейчас (* попутно), было = из found/, rN = держится после N раундов")
        self.log("\n".join(lines))

    def run(self) -> int:
        a = self.a
        t0 = time.time()
        self.event(kind="config", **{k: (str(v) if isinstance(v, Path) else sorted(v) if isinstance(v, set) else v)
                                     for k, v in vars(a).items()})
        tasks = task_dirs(a.problems, a.tasks)
        with ThreadPoolExecutor(a.parallel) as ex:
            list(ex.map(self.prepare, tasks))
            self.table("после фазы 0 (spec + стресс)")
            for rnd in range(1, a.rounds + 1):
                if self.stop.is_set():
                    break
                list(ex.map(lambda n: self.attack_task(n, rnd), list(self.judges)))
                self.table(f"после раунда {rnd}")
        self.log(f"Классы гипотез [проверено, взломало цель]: {self.stats}")
        for n, c in sorted(self.checker_errors.items()):
            self.log(f"ВНИМАНИЕ [{n}]: checker {c} раз отверг вывод правильного решения, он ошибается. WA этой задачи "
                     f"проверь вердиктом системы; стоит перегенерировать: --tasks {n} --respec")
        self.log(f"Время {round((time.time() - t0) / 60, 1)} мин. Лог: {self.rundir}/log.jsonl. "
                 f"Сдать: python -m agent.pack и загрузить submit.zip")
        self.event(kind="summary", tokens=self.tokens, total_tokens=self.total_tokens, stats=self.stats,
                   quota_hit=self.stop.is_set(), checker_errors=self.checker_errors,
                   minutes=round((time.time() - t0) / 60, 1),
                   status={f"{n}-{k}": v for (n, k), v in self.status.items()})
        if self.stop.is_set():
            self.log("Квота кончилась. Всё найденное сохранено. Запусти ту же команду позже: продолжит с того же места.")
            return 2
        return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Агент для поиска контртестов")
    ap.add_argument("--problems", type=Path, default=Path("problems"))
    ap.add_argument("--tasks", nargs="+", help="номера задач (по умолчанию все)")
    ap.add_argument("--pairs", nargs="+", metavar="N-K",
                    help="атаковать только пары вида 1-5 3-2; без --tasks задачи выводятся из пар")
    ap.add_argument("--retry-found", action="store_true",
                    help="повторно атаковать и accepted-тесты; rejected/unknown всегда считаются нерешёнными")
    ap.add_argument("--fresh-memory", action="store_true",
                    help="начать LLM-рассуждение по выбранным парам заново, не удаляя старые логи")
    ap.add_argument("--rounds", type=int, default=3, help="раундов на пару (суммарно по всем запускам)")
    ap.add_argument("--hyp", type=int, default=2, help="гипотез за раунд (для экономного прогона: 1)")
    ap.add_argument("--tests", type=int, default=200, help="seed на гипотезу")
    ap.add_argument("--time", type=float, default=30.0, help="секунд на гипотезу")
    ap.add_argument("--stress-tests", type=int, default=3000)
    ap.add_argument("--stress-time", type=float, default=60.0, help="секунд стресса на задачу")
    ap.add_argument("--budget", type=int, default=60000, help="токенов на задачу за запуск")
    ap.add_argument("--total-budget", type=int, default=DEFAULT_TOTAL_BUDGET,
                    help="общий токенный бюджет текущего запуска (0 = без ограничения; по умолчанию 80 000)")
    ap.add_argument("--round-reserve", type=int, default=ROUND_TOKEN_RESERVE,
                    help="консервативный резерв токенов на один LLM-раунд")
    ap.add_argument("--spec-reserve", type=int, default=SPEC_TOKEN_RESERVE,
                    help="консервативный резерв токенов на одну некэшированную Spec-фазу")
    ap.add_argument("--parallel", type=int, default=3, help="задач одновременно")
    ap.add_argument("-j", "--workers", type=int, default=0, help="потоков на прогон тестов (0 = ядра / число задач)")
    ap.add_argument("--no-stress", action="store_true")
    ap.add_argument("--no-cot", action="store_true")
    ap.add_argument("--no-experts", action="store_true")
    critic_group = ap.add_mutually_exclusive_group()
    critic_group.add_argument("--critic", action="store_true",
                              help="добавить проверку гипотез отдельным LLM-запросом (дороже)")
    critic_group.add_argument("--no-critic", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--no-repair", action="store_true", help="не чинить генераторы по ошибке или слабому TLE")
    ap.add_argument("--repair-limit", type=int, default=1,
                    help="максимум LLM-ремонтов генератора в одном раунде (по умолчанию 1)")
    ap.add_argument("--oneshot", action="store_true", help="Аналитик и Writer одним запросом")
    ap.add_argument("--respec", action="store_true", help="перегенерировать validator/gen/checker")
    ap.add_argument("--no-cross", action="store_true", help="не проверять тесты на других решениях задачи")
    ap.add_argument("--no-save", action="store_true", help="не писать в found/")
    a = ap.parse_args(argv)
    if any(x < 0 for x in (a.budget, a.total_budget, a.round_reserve, a.spec_reserve, a.repair_limit)):
        ap.error("токенные бюджеты и резервы не могут быть отрицательными")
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
        a.workers = max(2, (os.cpu_count() or 4) // min(a.parallel, n_tasks))
    try:
        manifest.load(a.problems)
    except ValueError as e:  # битый problems/submission.json: падаем до того, как потратить токены
        ap.error(str(e))
    return Agent(a).run()


if __name__ == "__main__":
    sys.exit(main())
