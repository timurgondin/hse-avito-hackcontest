"""Прогоны генератора и судьи, подтверждение TLE и телеметрия."""
from __future__ import annotations

import hashlib
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agent.config import (BATCHES_PER_WORKER, DUP_STOP_COUNT, DUP_TEST_RATIO, FIRST_BATCH_SIZE, GEN_TIMEOUT,
                          INVALID_SAMPLE_CHARS, INVALID_STOP_TESTS, SINGLE_TEST_DUP_LIMIT, TLE_CONFIRM_RUNS)
from agent.judge import PYTHON, TOOL_ENV, Judge, canonical_test, last_line, run
from agent.models import Hypothesis, HypResult
from agent.services.gen_prep import prepare_generator, repair_stdlib_imports


def _confirm_tle(j: Judge, k: str, inp: str, first) -> tuple[bool, list]:
    """Повторяет один и тот же автоматически построенный вход до сохранения TLE.

    Время зависит от нагрузки машины, поэтому однократного локального TLE недостаточно для посылки. Вход не
    меняется: мы подтверждаем именно свойство найденной конструкции, а не удачную флуктуацию одного seed.
    """
    verdicts = [first]
    for _ in range(TLE_CONFIRM_RUNS - 1):
        verdicts.append(j.judge(inp, [k])[k])
    return all(v.verdict == "TLE" for v in verdicts), verdicts

def execute(j: Judge, code: str, name: str, primary: str | None, broken: set, workdir: Path, *,
            others: list[str], max_tests: int, time_budget: float, workers: int, save: bool, trust_wa: bool,
            force_save: bool | set[str] = False, first_seed: int = 1, hyp: Hypothesis | None = None,
            lock: threading.Lock | None = None) -> HypResult:
    """Гоняет генератор с seed = first_seed, ... пока цель не взломана или не кончились тесты/время.
    primary=None: стресс, цель = все решения из others."""
    h = hyp or Hypothesis(0, "stress", "WA", "случайные маленькие тесты")
    res = HypResult(h.idx, h.cls, h.type, h.trigger)
    code, static_error = prepare_generator(code)
    if static_error:
        res.gen_errors = 1
        res.gen_error = static_error
        res.needs_repair = True
        res.repair_reason = f"генератор не проходит статическую проверку: {static_error}"
        res.stop = "генератор не запускаю"
        return res
    gen = workdir / f"{name}.py"
    gen.write_text(repair_stdlib_imports(code), encoding="utf-8")
    lock = lock or threading.Lock()
    seen: set[bytes] = set()
    seen_lock = threading.Lock()
    pending: dict[str, tuple[int, str, object]] = {}  # WA по checker'у: сохраним в конце, если checker не сбоил
    is_tle_hypothesis = h.cls == "tle" or h.type == "TLE"
    t0 = time.time()

    def keep(k: str, s: int, inp: str, v) -> None:
        """Взлом в workdir и в found/ (поверх старого теста, если пару атакуют заново). Вызывать под lock."""
        (workdir / f"hack-{j.n}-{k}.in").write_bytes(inp.encode())
        overwrite = force_save if isinstance(force_save, bool) else k in force_save
        saved = j.save(k, inp, force=overwrite) if save else None
        res.hacked[k] = {"verdict": v.verdict, "seed": s, "why": v.why[:200], "saved": str(saved) if saved else None,
                         "valid": v.valid}  # None: валидатора нет или он не успел

    def observe(k: str, v, inp: str, s: int, stat_k: str) -> None:
        """Собирает телеметрию основной цели для следующего автономного шага."""
        if k != stat_k:
            return
        size = len(inp.encode())
        res.max_input_bytes = max(res.max_input_bytes, size)
        if v.cpu is not None and v.cpu > res.max_cpu:
            res.max_cpu, res.ref_cpu_at_max = v.cpu, v.ref_cpu or 0.0
            res.best_input_bytes, res.best_seed = size, s

    def one(seed: int, ks: list[str]):
        # Генератору нельзя позволять сначала записать десятки МиБ, если в условии задан меньший входной лимит:
        # это лишь маскирует невалидную конструкцию как медленную. Запас в 1 байт нужен для точной диагностики
        # превышения, а не для построения теста.
        generated_limit = j.max_input + 1 if j.max_input is not None else None
        g = run([PYTHON, str(gen), str(seed)], "", GEN_TIMEOUT, env=TOOL_ENV, out_limit=generated_limit)
        if g.status != "OK" or not g.out.strip():
            return seed, None, f"{g.status}: {last_line(g.err) or 'пустой вывод'}", None
        out = canonical_test(g.out)  # судим и сохраняем ровно то, что пройдёт строгий формат тест-системы
        digest = hashlib.sha1(out.encode()).digest()
        with seen_lock:
            if digest in seen:
                return seed, out, "dup", None
            seen.add(digest)
        return seed, out, None, j.judge(out, ks)

    seed = first_seed - 1
    last = first_seed - 1 + max_tests
    with ThreadPoolExecutor(workers) as ex:
        while True:
            alive = [k for k in ([primary] if primary else []) + others if k not in broken]
            if primary and primary in broken:
                res.stop = "взломано"
                break
            if not alive:
                res.stop = "всё взломано"
                break
            if seed >= last:
                res.stop = "кончились seed"
                break
            if time.time() - t0 > time_budget:
                res.stop = "кончилось время"
                break
            # Генератор детерминирован по seed: если он упал, завис или ничего не напечатал, другие seed почти
            # наверняка дадут то же. Останавливаемся сразу, ошибка уйдёт в ремонт того же генератора.
            if res.gen_errors >= 1 and res.tests == 0:
                res.stop = "генератор падает"
                break
            if res.tests >= INVALID_STOP_TESTS and res.verdicts.get("INVALID", 0) == res.tests:
                res.stop = "все тесты невалидны"
                break
            # Для обычных гипотез одинаковые seed не дают нового покрытия. Для TLE один и тот же
            # максимальный вход допустим, поэтому просто не считаем это ошибкой генератора.
            if not is_tle_hypothesis and res.tests == 1 and res.dups >= SINGLE_TEST_DUP_LIMIT:
                res.stop = "генератор не зависит от seed"
                break
            if not is_tle_hypothesis and res.dups >= DUP_STOP_COUNT and res.dups > DUP_TEST_RATIO * res.tests:
                res.stop = "генератор повторяется"
                break
            # Первая пачка маленькая: повтор виден сразу.
            size = (FIRST_BATCH_SIZE if seed < first_seed - 1 + FIRST_BATCH_SIZE
                    else BATCHES_PER_WORKER * workers)
            batch = list(range(seed + 1, min(seed + size, last) + 1))
            seed = batch[-1]
            stat_k = alive[0]
            for s, inp, err, verdicts in ex.map(lambda s: one(s, alive), batch):
                if err == "dup":
                    res.dups += 1
                    continue
                if err:
                    res.gen_errors += 1
                    res.gen_error = res.gen_error or err
                    continue
                res.tests += 1
                for k, v in verdicts.items():
                    # Повторно проверяем только TLE. WA/RE уже имеют дискретное, не зависящее от нагрузки
                    # свидетельство; для TLE нельзя сохранять единичное колебание скорости машины.
                    if v.verdict == "TLE":
                        confirmed, repetitions = _confirm_tle(j, k, inp, v)
                        res.tle_checks += len(repetitions)
                        res.tle_confirmed += int(confirmed)
                        for repeated in repetitions:
                            observe(k, repeated, inp, s, stat_k)
                        if not confirmed:
                            cpus = [x.cpu for x in repetitions if x.cpu is not None]
                            confirmed_runs = sum(x.verdict == "TLE" for x in repetitions)
                            v.verdict = "UNSURE"
                            v.why = (f"TLE не подтвердился в {confirmed_runs}/"
                                     f"{len(repetitions)} одинаковых прогонах"
                                     + (f"; CPU {min(cpus):.2f}–{max(cpus):.2f} с" if cpus else ""))
                    else:
                        observe(k, v, inp, s, stat_k)
                    if k == stat_k:
                        res.verdicts[v.verdict] = res.verdicts.get(v.verdict, 0) + 1
                        if v.verdict == "OK" and not res.sample_ok:
                            res.sample_ok = inp[:400]
                        if v.verdict == "INVALID" and not res.invalid_why:
                            res.invalid_why = v.why[:200]
                            res.invalid_sample = inp[:INVALID_SAMPLE_CHARS]
                        if v.verdict == "BAD_TEST" and not res.bad_why:
                            res.bad_why = v.why[:200]
                    if v.hack and v.verdict == "WA" and not trust_wa:
                        # checker задачи уже сбоил: WA не засчитываем, но сохраняем. Когда оркестратор починит
                        # checker, он перепроверит эти тесты (Agent.rejudge_suspects).
                        with lock:
                            if k not in broken and k not in res.suspect:
                                (workdir / f"hack-{j.n}-{k}.in.suspect").write_bytes(inp.encode())
                                res.suspect[k] = {"verdict": v.verdict, "seed": s, "why": v.why[:200],
                                                  "checker_errors": 0}
                        continue
                    if v.hack:
                        with lock:
                            if k in broken:
                                continue
                            broken.add(k)
                            if j.check and v.verdict == "WA":
                                pending[k] = (s, inp, v)
                            else:
                                keep(k, s, inp, v)
    # Ответ неединственный: WA ставит LLM-checker. Если он хоть раз отверг вывод эталона, он ошибается,
    # и его WA может быть ложным (так было с 3-3 и 3-5). Такие тесты в found/ не кладём.
    bad = res.verdicts.get("CHECKER_ERROR", 0)
    for k, (s, inp, v) in pending.items():
        with lock:
            if not bad:
                keep(k, s, inp, v)
                continue
            broken.discard(k)
        (workdir / f"hack-{j.n}-{k}.in.suspect").write_bytes(inp.encode())
        res.suspect[k] = {"verdict": v.verdict, "seed": s, "why": v.why[:200], "checker_errors": bad}
    if res.gen_errors and not res.tests:
        res.needs_repair, res.repair_reason = True, f"генератор не выдал тест: {res.gen_error}"
    elif res.tests and res.verdicts.get("INVALID", 0) == res.tests:
        res.needs_repair, res.repair_reason = True, f"все тесты невалидны: {res.invalid_why}"
    elif primary and primary not in broken and is_tle_hypothesis:
        res.needs_repair = True
        res.repair_reason = (f"TLE-гипотеза не подтверждена: максимум CPU {res.max_cpu:.2f} с, "
                             f"эталон {res.ref_cpu_at_max:.2f} с, размер {res.best_input_bytes} байт, TL {j.tl} с")
    res.seconds = round(time.time() - t0, 1)
    return res
