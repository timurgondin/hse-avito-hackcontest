"""Атаки на неправильные решения.

stress()  фаза 0: генератор маленьких тестов от Spec-агента против всех решений задачи, 0 токенов.
round_()  раунд атаки на одну пару:
            Аналитик (CoT, память неудач) → гипотезы {class, type, trigger}
            Роутер: класс → эксперт (приёмы класса) и параметры прогона
            Writer: генераторы под гипотезы с приёмами выбранных экспертов
            Исполнитель: seed 1, 2, ... → validator → судья (попутно и другие решения задачи)
            Итог раунда превращается в память для следующего раунда (Reflexion).
          В режиме oneshot Аналитик и Writer объединены в один запрос (дешевле, для сравнения).
"""
from __future__ import annotations

import ast
import hashlib
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path

from agent import llm, prompts
from agent.common import code_block, fenced, source, statement
from agent.judge import PYTHON, TOOL_ENV, Judge, last_line, run

ANALYST_TOKENS = 1400   # только короткие структурированные гипотезы, без длинного CoT
CRITIC_TOKENS = 1200    # дополнительный, выключенный по умолчанию режим проверки
WRITER_TOKENS = 1500    # один компактный генератор за вызов
REPAIR_TOKENS = 1100    # только восстановление исполняемого генератора, без повторного анализа
ONESHOT_TOKENS = 5000
SALVAGE_TOKENS = 650    # дозапрос «только гипотезы», если ответ неполный
# Writer просят генератор не дольше 2 с; 5 с — запас на нагрузку от параллельных задач. Сломанный генератор
# много времени не съест: execute() останавливает гипотезу после первой же ошибки генератора.
GEN_TIMEOUT = 5.0
TLE_CONFIRM_RUNS = 3


@dataclass
class Hypothesis:
    idx: int
    cls: str         # edge / tle / overflow / precision / hash / logic / re / stress
    type: str        # WA / RE / TLE
    trigger: str
    mechanism: str = ""
    construction: str = ""
    cost: str = ""
    code: str = ""


@dataclass
class HypResult:
    idx: int
    cls: str
    type: str
    trigger: str
    tests: int = 0
    dups: int = 0
    gen_errors: int = 0
    gen_error: str = ""
    verdicts: dict = field(default_factory=dict)   # вердикты основной цели
    hacked: dict = field(default_factory=dict)     # k -> {"verdict", "seed", "why", "saved"}
    suspect: dict = field(default_factory=dict)    # k -> WA по checker'у, который в этом прогоне отверг вывод эталона
    sample_ok: str = ""                            # тест, который цель выдержала
    max_cpu: float = 0.0                           # максимум CPU цели и эталон на том же тесте
    ref_cpu_at_max: float = 0.0
    max_input_bytes: int = 0
    best_input_bytes: int = 0
    best_seed: int = 0
    tle_checks: int = 0
    tle_confirmed: int = 0
    analysis_error: str = ""
    invalid_why: str = ""
    bad_why: str = ""
    needs_repair: bool = False
    repair_reason: str = ""
    seconds: float = 0.0
    stop: str = ""


@dataclass
class Config:
    cot: bool = True
    experts: bool = True
    oneshot: bool = False
    n_hyp: int = 2
    max_tests: int = 200
    time_budget: float = 30.0
    workers: int = 4
    save: bool = True
    force_save: bool = False
    cross: bool = True
    critic: bool = False
    repair: bool = True
    repair_limit: int = 1  # не больше одного дополнительного LLM-вызова на раунд


# ----------------------------------------------------------------- исполнитель

def route(cls: str, cfg: Config) -> dict:
    """Роутер: параметры прогона по классу гипотезы."""
    if cls == "tle":
        # У TLE допустим единственный детерминированный worst-case, но оставляем несколько seed для
        # генераторов, которые строят близкие максимальные варианты. Подтверждение времени отдельно.
        return {"max_tests": 5, "workers": 1, "time_budget": cfg.time_budget * 2}
    if cls in ("logic", "hash"):  # генератор сам ищет контрпример, каждый seed дорогой
        return {"max_tests": min(40, cfg.max_tests), "workers": cfg.workers, "time_budget": cfg.time_budget * 1.5}
    return {"max_tests": cfg.max_tests, "workers": cfg.workers, "time_budget": cfg.time_budget}


def _repair_stdlib_imports(code: str) -> str:
    """Дописывает в генератор от LLM явно забытые import random / sys / time / math.

    Только синтаксический ремонт, логику теста не трогаем: без него `random.seed(...)` без импорта сжигает весь
    раунд. Код с `from __future__` не трогаем: этот импорт обязан стоять первым."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code
    if any(isinstance(n, ast.ImportFrom) and n.module == "__future__" for n in tree.body):
        return code
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.asname or alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.update(alias.asname or alias.name for alias in node.names)
    used = {node.value.id for node in ast.walk(tree) if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)}
    missing = [name for name in ("random", "sys", "time", "math") if name in used and name not in imported]
    if not missing:
        return code
    return "".join(f"import {name}\n" for name in missing) + code


def _has_stdout_call(tree: ast.AST) -> bool:
    """У генератора должен быть хотя бы один очевидный вывод в stdout.

    Это не пытается доказывать достижимость ветки: задача — отсечь ответы модели, в которых вместо программы
    остались только рассуждения или незаконченная функция. Редкие экзотические способы вывода всё равно пройдут
    обычный запуск в execute().
    """
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if isinstance(node.func, ast.Name) and node.func.id == "print":
            return True
        if isinstance(node.func, ast.Attribute) and node.func.attr in {"write", "writelines"}:
            return True
    return False


def _calls_main_at_module_level(tree: ast.Module) -> bool:
    """Есть ли запуск main() вне тела функции; иначе типичный ответ модели молча ничего не печатает."""
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for child in ast.walk(node):
            if (isinstance(child, ast.Call) and isinstance(child.func, ast.Name)
                    and child.func.id == "main"):
                return True
    return False


def prepare_generator(code: str) -> tuple[str, str]:
    """Делает безопасный синтаксический ремонт и возвращает (код, причина непригодности).

    LLM очень часто отдаёт корректную функцию main(), но забывает её вызвать. Это механическая ошибка обвязки,
    поэтому исправляем её локально, не меняя построение входа и не подставляя никаких тестовых данных.
    """
    code = _strip_label(code).strip()
    if not code:
        return code, "Writer не вернул исходный код генератора"
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return code, f"синтаксическая ошибка генератора: {e.msg} (строка {e.lineno})"
    has_main = any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "main"
                   for node in tree.body)
    if has_main and not _calls_main_at_module_level(tree):
        code += "\n\nif __name__ == '__main__':\n    main()\n"
        tree = ast.parse(code)
    if not _has_stdout_call(tree):
        return code, "в исходнике генератора нет вызова print/sys.stdout.write"
    return code, ""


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
    gen.write_text(_repair_stdlib_imports(code), encoding="utf-8")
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
        res.hacked[k] = {"verdict": v.verdict, "seed": s, "why": v.why[:200], "saved": str(saved) if saved else None}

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
        digest = hashlib.sha1(g.out.encode()).digest()
        with seen_lock:
            if digest in seen:
                return seed, g.out, "dup", None
            seen.add(digest)
        return seed, g.out, None, j.judge(g.out, ks)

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
            if res.tests >= 20 and res.verdicts.get("INVALID", 0) == res.tests:
                res.stop = "все тесты невалидны"
                break
            # Для обычных гипотез одинаковые seed не дают нового покрытия. Для TLE один и тот же
            # максимальный вход допустим, поэтому просто не считаем это ошибкой генератора.
            if not is_tle_hypothesis and res.tests == 1 and res.dups >= 3:
                res.stop = "генератор не зависит от seed"
                break
            if not is_tle_hypothesis and res.dups >= 20 and res.dups > 3 * res.tests:
                res.stop = "генератор повторяется"
                break
            size = 3 if seed < first_seed - 1 + 3 else 2 * workers  # первая пачка маленькая: повтор виден сразу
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
                        if v.verdict == "BAD_TEST" and not res.bad_why:
                            res.bad_why = v.why[:200]
                    if v.hack and (v.verdict != "WA" or trust_wa):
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


def stress(j: Judge, broken: set, workdir: Path, *, tests: int, time_budget: float, workers: int, save: bool,
           trust_wa: bool, force_save: bool | set[str] = False, targets: list[str] | None = None,
           first_seed: int = 1, log=print) -> HypResult | None:
    gen = j.task / "gen.py"
    if not gen.exists():
        return None
    workdir.mkdir(parents=True, exist_ok=True)
    candidates = targets if targets is not None else list(j.wrong)
    others = [k for k in candidates if k in j.wrong and k not in broken]
    if not others:
        return None
    r = execute(j, gen.read_text(encoding="utf-8"), "stress", None, broken, workdir, others=others,
                max_tests=tests, time_budget=time_budget, workers=workers, save=save, trust_wa=trust_wa,
                force_save=force_save, first_seed=first_seed)
    hacks = "  ".join(f"HACK {j.n}-{x} {d['verdict']}" for x, d in r.hacked.items())
    log(f"[{j.n}] стресс: {r.tests} тестов за {r.seconds}s ({r.stop})  {hacks or 'без взломов'}")
    if r.suspect:
        log(f"[{j.n}] checker отверг вывод эталона {r.verdicts.get('CHECKER_ERROR', 0)} раз, WA не сохраняю: "
            f"{', '.join(f'{j.n}-{x}' for x in r.suspect)} (перегенерируй checker: --tasks {j.n} --respec)")
    return r


# ----------------------------------------------------------------- LLM-шаги

def _section(text: str, word: str) -> list[tuple[int, str]]:
    """Разбивает ответ по заголовкам «### <word> N», «**<word> N**», «<word> N:», «### <word> для гипотезы N».
    [(N, тело)]."""
    head = re.compile(rf"^[ \t]*(?:#{{1,6}}[ \t]*\**[ \t]*|\*\*[ \t]*|){word}\b[^\d\n]{{0,25}}(\d+)?[^\n]*$",
                      re.M | re.I)
    marks = list(head.finditer(text))
    if any(m.group(1) for m in marks):  # есть нумерованные: «**Генератор:**» внутри секции не заголовок (10-4)
        marks = [m for m in marks if m.group(1)]
    out = []
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        out.append((int(m.group(1)) if m.group(1) else i + 1, body))
    return out


def _field(body: str, name: str, allowed: tuple | None = None) -> str:
    # Не обрезаем описание на первом ` или *: в mechanism регулярно встречаются имена функций и умножение.
    m = re.search(rf"^[ \t]*\**{re.escape(name)}\**[ \t]*:[ \t]*(.*)$", body, re.I | re.M)
    val = m.group(1).strip().strip("*").strip() if m else ""
    if val.startswith("`") and val.endswith("`"):
        val = val[1:-1].strip()
    if allowed:
        low = val.lower()
        val = next((a for a in allowed if a.lower() in low), "")
    return val


def _hypothesis(idx: int, body: str, code: str = "") -> Hypothesis:
    return Hypothesis(
        idx=idx,
        cls=_field(body, "class", prompts.CLASSES) or "logic",
        type=_field(body, "type", ("TLE", "WA", "RE")) or "WA",
        trigger=_field(body, "trigger"),
        mechanism=_field(body, "mechanism"),
        construction=_field(body, "construction"),
        cost=_field(body, "cost"),
        code=code,
    )


def parse_hypotheses(text: str, with_code: bool, *, preserve_indices: bool = False) -> list[Hypothesis]:
    hyps = []
    # Модель иногда соблюдает формат, но пишет заголовок по-английски: не выбрасываем такой раунд.
    sections = _section(text, "Гипотеза") or _section(text, "Hypothesis")
    for section_idx, body in sections:
        code = next((c for info, c in fenced(body) if info in ("python", "py", "python3", "")), "")
        if with_code and not code:
            continue
        if not with_code and not re.search(r"(class|type|trigger)\**\s*:", body, re.I):
            continue  # строка «Гипотеза ...» внутри рассуждений, а не заголовок
        idx = section_idx if preserve_indices and section_idx > 0 else len(hyps) + 1
        hyps.append(_hypothesis(idx, body, code))
    if with_code and not hyps:  # формат не соблюдён: берём python-блоки, похожие на генераторы
        for info, code in fenced(text):
            if info.lower().startswith("py") and "sys.argv" in code:
                hyps.append(Hypothesis(len(hyps) + 1, "logic", "WA", "", code=code))
    return hyps


def format_hypothesis(h: Hypothesis) -> str:
    """Один машиночитаемый блок: Writer и repair не должны терять доказательство аналитика."""
    return "\n".join((
        f"### Гипотеза {h.idx}",
        f"class: {h.cls}",
        f"type: {h.type}",
        f"trigger: {h.trigger or 'не указан'}",
        f"mechanism: {h.mechanism or 'не указан'}",
        f"construction: {h.construction or 'не указана'}",
        f"cost: {h.cost or 'не указана'}",
    ))


def format_memory(results: list[dict], tl: float) -> str:
    lines = []
    for r in results:
        head = f"- [{r['cls']}/{r['type']}] {r['trigger'] or 'без описания'}"
        details = []
        if r.get("mechanism"):
            details.append(f"механизм: {r['mechanism']}")
        if r.get("construction"):
            details.append(f"конструкция: {r['construction']}")
        if r.get("analysis_error"):
            lines.append(f"{head} → аналитик не дал пригодной конструкции: {r['analysis_error']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: выведи другую полную конструкцию, а не генератор.")
        elif r["gen_errors"] and not r["tests"] and r.get("gen_error", "").startswith("INPUT_LIMIT:"):
            lines.append(f"{head} → construction превысила точный лимит размера входа: {r['gen_error']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: замени construction на совместимое с байтовым лимитом семейство, "
                         "а не пытайся напечатать прежний большой вход."
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["gen_errors"] and not r["tests"]:
            lines.append(f"{head} → генератор падает: {r['gen_error']}. Гипотеза НЕ ПРОВЕРЕНА: "
                         "исправь генератор и проверь ту же причину"
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["tests"] and r["verdicts"].get("INVALID", 0) == r["tests"]:
            lines.append(f"{head} → все тесты нарушают ограничения: {r['invalid_why']}. Гипотеза НЕ ПРОВЕРЕНА: "
                         "построй допустимый тест для той же причины"
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["bad_why"] and r["verdicts"].get("BAD_TEST", 0) * 2 >= r["tests"]:
            lines.append(f"{head} → правильное решение падает на этих тестах, значит они нарушают условие: {r['bad_why']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: исправь вход"
                         + (f" ({'; '.join(details)})" if details else ""))
        elif r["verdicts"].get("CHECKER_ERROR", 0):
            lines.append(f"{head} → checker дал ошибку на {r['verdicts']['CHECKER_ERROR']} тестах; "
                         "WA здесь пока недостоверен, ищи только RE/TLE или другой класс ошибки")
        else:
            v = ", ".join(f"{k} {c}" for k, c in r["verdicts"].items())
            msg = f"{head} → {r['tests']} тестов, вердикты [{v}]"
            if r["tests"] <= 2 and r.get("dups", 0) >= 3:
                msg += " (генератор печатал один и тот же тест при любом seed, гипотеза толком не проверена)"
            if r["type"] == "TLE" or r["cls"] == "tle":
                msg += (f"; максимум времени неправильного {r['max_cpu']:.2f} с "
                        f"(правильное {r['ref_cpu_at_max']:.2f} с) при TL {tl} с, "
                        f"размер {r.get('best_input_bytes', 0)} байт")
                if r.get("tle_checks"):
                    msg += (f"; подтверждённых TLE-серий: {r.get('tle_confirmed', 0)}, "
                            f"проверочных запусков: {r['tle_checks']}")
                if r.get("needs_repair"):
                    msg += f"; НУЖНО МАСШТАБИРОВАТЬ ТУ ЖЕ КОНСТРУКЦИЮ: {r.get('repair_reason', '')}"
            if r["sample_ok"]:
                msg += f"; пример теста, где ответы совпали: {' / '.join(r['sample_ok'].strip().splitlines())[:200]}"
            if details:
                msg += f"; {'; '.join(details)}"
            lines.append(msg)
    return "\n".join(lines)


def _limits(j: Judge) -> str:
    size = (f"точный лимит размера входа: {j.max_input} байт" if j.max_input is not None
            else "точный лимит размера входа в условии не найден")
    return f"CPU TL: {j.tl:g} с; память: {j.ml:g} МиБ; {size}."


def _node_has_mod(node: ast.AST) -> bool:
    return any(isinstance(item, ast.BinOp) and isinstance(item.op, ast.Mod) for item in ast.walk(node))


def _subscript_base(node: ast.AST) -> str:
    """Имя контейнера в простом table[index]. Для подсказки не нужна деобфускация кода."""
    return node.id if isinstance(node, ast.Name) else ""


def _top_level_stdin_position(tree: ast.Module) -> tuple[int | None, bool]:
    """Индекс первого top-level чтения stdin и наличие break после него.

    Вызовы input внутри объявленной функции не считаем: сама функция до чтения stdin ещё не исполняется.
    Это только дешёвое синтаксическое наблюдение, а не доказательство сложности.
    """
    def reads_stdin(node: ast.AST) -> bool:
        for item in ast.walk(node):
            if not isinstance(item, ast.Call):
                continue
            if isinstance(item.func, ast.Name) and item.func.id == "input":
                return True
            if (isinstance(item.func, ast.Attribute) and item.func.attr in {"read", "readline", "readlines"}
                    and isinstance(item.func.value, ast.Attribute)
                    and isinstance(item.func.value.value, ast.Name)
                    and item.func.value.value.id == "sys" and item.func.value.attr == "stdin"):
                return True
        return False

    first = next((idx for idx, node in enumerate(tree.body)
                  if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and reads_stdin(node)),
                 None)
    if first is None:
        return None, False
    return first, any(isinstance(item, ast.Break) for node in tree.body[first + 1:] for item in ast.walk(node))


def _cpp_loop_helpers(code: str) -> list[str]:
    """Находит простые C++ helper-функции с циклом, которые несколько раз вызываются в исходнике.

    Это намеренно лишь lint: он не утверждает наличие TLE, а обращает внимание модели на возможное умножение
    сложности при вызове helper-а из вложенных циклов.
    """
    head = re.compile(
        r"\b(?:void|bool|char|short|int|long(?:\s+long)?|float|double|auto|std::[\w:<>]+)\s+"
        r"([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{"
    )
    found = []
    for match in head.finditer(code):
        depth, pos = 1, match.end()
        while pos < len(code) and depth:
            depth += (code[pos] == "{") - (code[pos] == "}")
            pos += 1
        body = code[match.end():pos - 1]
        name = match.group(1)
        if (re.search(r"\b(?:for|while|do)\b", body)
                and len(re.findall(rf"\b{re.escape(name)}\s*\(", code)) >= 3):
            found.append(name)
    return found


def _static_signals(wrong_src: Path, correct_src: Path) -> str:
    """Возвращает до двух общих наблюдений о программе, не создавая и не подставляя тесты."""
    wrong = wrong_src.read_text(encoding="utf-8")
    correct = correct_src.read_text(encoding="utf-8")
    signals: list[str] = []
    if wrong_src.suffix == ".py":
        try:
            wrong_tree = ast.parse(wrong)
        except SyntaxError:
            wrong_tree = None
        try:
            correct_tree = ast.parse(correct) if correct_src.suffix == ".py" else None
        except SyntaxError:
            correct_tree = None
        if wrong_tree is not None:
            first_read, _ = _top_level_stdin_position(wrong_tree)
            if first_read is not None:
                loops = sum(isinstance(node, (ast.For, ast.AsyncFor, ast.While))
                            for node in wrong_tree.body[:first_read])
                if loops:
                    early = ""
                    if correct_tree is not None and _top_level_stdin_position(correct_tree)[1]:
                        early = (" У эталона после чтения входа есть break: первой проверь минимальный "
                                 "допустимый вход, который вызывает этот ранний выход; не раздувай вход без "
                                 "необходимости.")
                    signals.append("До первого чтения stdin неверное решение безусловно выполняет "
                                   f"{loops} цикл(а). Это приоритетная TLE-гипотеза даже на малом входе.{early}")

            raw_buckets: set[str] = set()
            for call in ast.walk(wrong_tree):
                if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                        and call.func.attr == "append" and isinstance(call.func.value, ast.Subscript)
                        and call.args):
                    continue
                bucket = call.func.value
                name = _subscript_base(bucket.value)
                if name and _node_has_mod(bucket.slice) and not _node_has_mod(call.args[0]):
                    raw_buckets.add(name)
            for comparison in ast.walk(wrong_tree):
                if not (isinstance(comparison, ast.Compare)
                        and any(isinstance(op, ast.In) for op in comparison.ops)):
                    continue
                if any(isinstance(right, ast.Subscript) and _subscript_base(right.value) in raw_buckets
                       and _node_has_mod(right.slice) for right in comparison.comparators):
                    signals.append("Остаток выбирает корзину, но в неё добавляются полные значения, а in "
                                   "сравнивает их на равенство. Одна коллизия остатка не доказывает WA.")
                    break
    elif wrong_src.suffix in {".cpp", ".cc", ".cxx"}:
        helpers = _cpp_loop_helpers(wrong)
        if helpers:
            signals.append(f"Helper {helpers[0]} содержит цикл и несколько раз вызывается в исходнике. "
                           "Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.")
    return "\n".join(f"- {item}" for item in signals[:2]) or (
        "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника."
    )


def _ctx(j: Judge, k: str) -> dict:
    correct_src = source(j.task, "correct")
    wrong_src = source(j.task, k)
    return {"statement": statement(j.task), "correct": code_block(correct_src), "wrong": code_block(wrong_src),
            "limits": _limits(j), "signals": _static_signals(wrong_src, correct_src)}


_EXAMPLE_HEADING = re.compile(r"^#{1,6}\s*(?:пример|examples?|sample)\b.*$", re.I | re.M)


def _generator_ctx(j: Judge) -> dict:
    """Минимальный контекст для Writer-а: ему нужен формат, а не весь исходник решения.

    Разделение анализа и конструирования резко уменьшает расход токенов и не даёт Writer-у заново рассуждать о
    баге вместо печати программы. Примеры условия отрезаем: генератор не должен копировать готовый вход из них.
    """
    text = statement(j.task)
    example = _EXAMPLE_HEADING.search(text)
    if example:
        text = text[:example.start()].rstrip()
    return {"statement": text, "limits": _limits(j)}


def _complete_hypothesis(h: Hypothesis) -> bool:
    """Нельзя тратить Writer-вызов на ответ аналитика без конструкции входа."""
    required = (h.trigger, h.mechanism, h.construction)
    if not all(x and not x.lower().startswith("не указан") for x in required):
        return False
    return h.type != "TLE" or bool(h.cost and not h.cost.lower().startswith("не указан"))


def analyst(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
    prompt = prompts.ANALYST.format(**_ctx(j, k), memory=mem, n_hyp=cfg.n_hyp,
                                    reasoning=prompts.REASONING_COT if cfg.cot else prompts.REASONING_NONE)
    msgs = [{"role": "user", "content": prompt}]
    text, usage = llm.ask(msgs, max_tokens=ANALYST_TOKENS, tag=tag)
    hyps = parse_hypotheses(text, with_code=False)[: cfg.n_hyp]
    if (not hyps or not any(_complete_hypothesis(h) for h in hyps)) and usage.get("finish") == "length":
        # Частичный структурированный ответ хуже отсутствующего: Writer иначе потратит много токенов на догадку.
        more = ("Предыдущий ответ обрезан или не содержит construction. Без рассуждений верни только полные "
                "блоки (### Гипотеза, class, type, trigger, mechanism, construction, cost); каждый блок обязан "
                "описывать допустимое семейство входов.")
        text2, u2 = llm.ask(msgs + [{"role": "assistant", "content": text}, {"role": "user", "content": more}],
                            max_tokens=SALVAGE_TOKENS, tag=tag + " salvage")
        usage = {**usage, "total_tokens": usage.get("total_tokens", 0) + u2.get("total_tokens", 0), "salvage": True}
        text = text + "\n\n--- дозапрос ---\n" + text2
        repaired_hyps = parse_hypotheses(text2, with_code=False)[: cfg.n_hyp]
        if any(_complete_hypothesis(h) for h in repaired_hyps):
            hyps = repaired_hyps
    if not hyps:  # формат не соблюдён: раунд уже оплачен, пусть Writer ищет малый контрпример; в памяти видно, что это фолбэк
        hyps = [Hypothesis(1, "logic", "WA", "аварийный поиск малого допустимого контрпримера")]
    return hyps, usage, text


def critic(j: Judge, k: str, hyps: list[Hypothesis], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    """Отсекает правдоподобные, но семантически ложные объяснения до написания генератора."""
    listing = "\n\n".join(format_hypothesis(h) for h in hyps)
    prompt = prompts.HYPOTHESIS_CRITIC.format(**_ctx(j, k), hyps=listing, n_hyp=len(hyps))
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=CRITIC_TOKENS, tag=tag)
    reviewed = parse_hypotheses(text, with_code=False, preserve_indices=True)
    if not reviewed:
        return hyps, usage, text
    # Критик обязан сохранить номер исходной гипотезы. Не сопоставляем их по позиции: если он отбросил или
    # переставил блок, construction другой причины нельзя незаметно приклеить к оставшейся.
    original = {h.idx: h for h in hyps}
    accepted, seen_idx = [], set()
    for new in reviewed:
        old = original.get(new.idx)
        if old is None or new.idx in seen_idx:
            continue
        new.trigger = new.trigger or old.trigger
        new.mechanism = new.mechanism or old.mechanism
        new.construction = new.construction or old.construction
        new.cost = new.cost or old.cost
        accepted.append(new)
        seen_idx.add(new.idx)
    return accepted or hyps, usage, text


def _extract_generator_code(text: str) -> str:
    """Берёт Python как из fenced-блока, так и из намеренно простого ответа Writer-а без Markdown."""
    blocks = [code for info, code in fenced(text) if info in ("python", "py", "python3", "")]
    if blocks:
        preferred = next((code for code in blocks if "sys.argv" in code or "print(" in code or ".write(" in code),
                         blocks[0])
        return _strip_label(preferred)
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines)
                  if re.match(r"\s*(?:#!|from\s+[A-Za-z_]|import\s+[A-Za-z_]|def\s+[A-Za-z_]|[A-Za-z_]\w*\s*=)",
                              line)), None)
    return _strip_label("\n".join(lines[start:])) if start is not None else ""


def writer(j: Judge, k: str, h: Hypothesis, cfg: Config, tag: str) -> tuple[str, dict, str]:
    advice = prompts.GENERATOR_ADVICE.get(h.cls, "") if cfg.experts else ""
    prompt = prompts.WRITER.format(**_generator_ctx(j), hypothesis=format_hypothesis(h), advice=advice)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=WRITER_TOKENS,
                          temperature=0, tag=tag)
    return _extract_generator_code(text), usage, text


def _repair_feedback(r: HypResult, j: Judge) -> str:
    verdicts = ", ".join(f"{name}: {count}" for name, count in sorted(r.verdicts.items())) or "нет"
    return "\n".join((
        f"причина ремонта: {r.repair_reason or 'генератор не дал проверяемого результата'}",
        f"тестов: {r.tests}; дубликатов: {r.dups}; ошибок генератора: {r.gen_errors}",
        f"ошибка генератора: {r.gen_error or 'нет'}",
        f"вердикты основной цели: {verdicts}",
        f"максимум CPU неверного: {r.max_cpu:.3f} с; эталона: {r.ref_cpu_at_max:.3f} с; TL: {j.tl:g} с",
        f"размер самого медленного входа: {r.best_input_bytes} байт; максимум среди входов: {r.max_input_bytes} байт",
        f"подтверждённых TLE-серий: {r.tle_confirmed}; проверочных запусков: {r.tle_checks}; "
        f"validator: {r.invalid_why or 'принимал'}",
    ))


def repair_generator(j: Judge, k: str, h: Hypothesis, feedback: str, tag: str) -> tuple[str, dict, str]:
    """Один короткий повтор Writer-а для той же причины, без пересылки его многотысячестрокового мусора."""
    prompt = prompts.GENERATOR_REPAIR.format(**_generator_ctx(j), hypothesis=format_hypothesis(h), feedback=feedback)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=REPAIR_TOKENS,
                          temperature=0, tag=tag)
    return _extract_generator_code(text), usage, text


def _strip_label(code: str) -> str:
    """Модель иногда пишет метку («generator 1») первой строкой кода вместо заголовка: убираем её."""
    lines = code.split("\n")
    first = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    if first is not None and re.fullmatch(r"\s*(?:#+\s*)?(?:gen|generator|генератор)[\s\d.:№]*", lines[first], re.I):
        return "\n".join(lines[first + 1:])
    return code


def oneshot(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
    prompt = prompts.ONESHOT.format(**_ctx(j, k), memory=mem, n_hyp=cfg.n_hyp,
                                    reasoning=prompts.REASONING_COT if cfg.cot else prompts.REASONING_NONE)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=ONESHOT_TOKENS, tag=tag)
    hyps = parse_hypotheses(text, with_code=True)[: cfg.n_hyp]
    for h in hyps:
        h.code = _strip_label(h.code)
    return hyps, usage, text


# ----------------------------------------------------------------- раунд

def round_(j: Judge, k: str, rnd: int, memory: list[dict], broken: set, workdir: Path, cfg: Config,
           trust_wa: bool, lock: threading.Lock, others: list[str] | None = None,
           force_save: bool | set[str] | None = None, log=print) -> dict:
    """Один раунд атаки на пару (j.n, k). Возвращает запись для лога; memory пополняется итогами гипотез."""
    workdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    base = f"{j.n}-{k} r{rnd}"
    tokens = 0
    writer_finish: dict[int, str] = {}
    if cfg.oneshot:
        hyps, u, text = oneshot(j, k, memory, cfg, f"oneshot {base}")
        tokens += u.get("total_tokens", 0)
        (workdir / f"r{rnd}-oneshot.md").write_text(text, encoding="utf-8")
    else:
        hyps, u, text = analyst(j, k, memory, cfg, f"analyst {base}")
        tokens += u.get("total_tokens", 0)
        (workdir / f"r{rnd}-analyst.md").write_text(text, encoding="utf-8")
        if hyps:
            if cfg.critic:
                hyps, uc, critique = critic(j, k, hyps, cfg, f"critic {base}")
                tokens += uc.get("total_tokens", 0)
                (workdir / f"r{rnd}-critic.md").write_text(critique, encoding="utf-8")

    others = (others if others is not None else [x for x in j.wrong if x != k]) if cfg.cross else []
    force_save = cfg.force_save if force_save is None else force_save
    results = []
    repairs_used = 0

    def remember(h: Hypothesis, r: HypResult) -> None:
        rd = asdict(r)
        results.append(rd)
        memory.append({
            "cls": rd["cls"], "type": rd["type"], "trigger": rd["trigger"],
            "mechanism": h.mechanism, "construction": h.construction, "cost": h.cost,
            **{key: rd[key] for key in ("tests", "dups", "verdicts", "gen_errors", "gen_error", "analysis_error", "sample_ok",
                                        "max_cpu", "ref_cpu_at_max", "max_input_bytes", "best_input_bytes",
                                        "best_seed", "tle_checks", "tle_confirmed", "invalid_why", "bad_why",
                                        "needs_repair", "repair_reason")},
        })

    def report(h: Hypothesis, r: HypResult, suffix: str = "") -> None:
        verd = ", ".join(f"{v} {c}" for v, c in sorted(r.verdicts.items(), key=lambda x: -x[1]))
        hacks = "  ".join(f"HACK {j.n}-{x} {d['verdict']}" for x, d in r.hacked.items())
        why = r.analysis_error or (r.gen_error if r.gen_errors and not r.tests else r.stop)
        if r.needs_repair:
            why = (why + "; " if why else "") + "нужен ремонт"
        log(f"{base}  гипотеза {h.idx} [{h.cls}/{h.type}]{suffix} {r.tests:>3} тестов [{verd}] "
            f"{r.seconds}s ({why})  {hacks}  | {h.trigger[:70]}")

    for h in hyps:
        if not cfg.oneshot:
            if not _complete_hypothesis(h):
                r = HypResult(h.idx, h.cls, h.type, h.trigger,
                              analysis_error="не заполнены trigger/mechanism/construction"
                                             + ("/cost" if h.type == "TLE" else ""),
                              stop="неполная гипотеза")
                remember(h, r)
                report(h, r)
                continue
            h.code, u2, text2 = writer(j, k, h, cfg, f"writer {base} h{h.idx}")
            tokens += u2.get("total_tokens", 0)
            writer_finish[h.idx] = u2.get("finish", "")
            (workdir / f"r{rnd}-h{h.idx}-writer.md").write_text(text2, encoding="utf-8")
        if not h.code:
            r = HypResult(h.idx, h.cls, h.type, h.trigger, gen_errors=1,
                          gen_error="Writer не вернул исходный код Python", needs_repair=True,
                          repair_reason="Writer не вернул исполняемый генератор")
            if not cfg.repair or repairs_used >= cfg.repair_limit:
                remember(h, r)
                report(h, r)
                continue
            feedback = _repair_feedback(r, j)
            if writer_finish.get(h.idx) == "length":
                feedback += "\nОтвет Writer был обрезан по лимиту: не продолжай рассуждение, сразу выведи компактный код."
            repaired, ur, repair_text = repair_generator(j, k, h, feedback, f"repair {base} h{h.idx}")
            repairs_used += 1
            tokens += ur.get("total_tokens", 0)
            (workdir / f"r{rnd}-h{h.idx}-repair.md").write_text(repair_text, encoding="utf-8")
            if not repaired:
                r.gen_error = "repair тоже не вернул блок Python"
                remember(h, r)
                report(h, r)
                continue
            h.code = repaired
        p = route(h.cls if h.type != "TLE" else "tle", cfg)
        r = execute(j, h.code, f"r{rnd}-h{h.idx}", k, broken, workdir, others=others, save=cfg.save,
                    trust_wa=trust_wa, force_save=force_save, hyp=h, lock=lock, **p)
        remember(h, r)
        report(h, r)
        if k in broken:
            break
        if cfg.repair and repairs_used < cfg.repair_limit and r.needs_repair:
            feedback = _repair_feedback(r, j)
            if writer_finish.get(h.idx) == "length":
                feedback += "\nОтвет Writer был обрезан по лимиту: не продолжай рассуждение, сразу выведи компактный код."
            repaired, ur, repair_text = repair_generator(j, k, h, feedback, f"repair {base} h{h.idx}")
            repairs_used += 1
            tokens += ur.get("total_tokens", 0)
            (workdir / f"r{rnd}-h{h.idx}-repair.md").write_text(repair_text, encoding="utf-8")
            if repaired:
                h.code = repaired
                repaired_result = execute(j, h.code, f"r{rnd}-h{h.idx}-repair", k, broken, workdir,
                                          others=others, save=cfg.save, trust_wa=trust_wa,
                                          force_save=force_save, hyp=h, lock=lock, **p)
                remember(h, repaired_result)
                report(h, repaired_result, " repair")
            else:
                note = "repair не вернул блок Python"
                r.gen_error = (r.gen_error + "; " if r.gen_error else "") + note
                r.repair_reason = (r.repair_reason + "; " if r.repair_reason else "") + note
                # Первый результат уже попал в event/memory; обновляем и его снимок, чтобы следующий раунд
                # видел, что ремонт был запрошен, но модель не вернула код.
                results[-1]["gen_error"] = r.gen_error
                results[-1]["repair_reason"] = r.repair_reason
                memory[-1]["gen_error"] = r.gen_error
                memory[-1]["repair_reason"] = r.repair_reason
        if k in broken:
            break
    return {"task": j.n, "k": k, "round": rnd, "mode": "oneshot" if cfg.oneshot else "analyst+writer",
            "cot": cfg.cot, "experts": cfg.experts, "critic": cfg.critic and not cfg.oneshot,
            "repair": cfg.repair, "repair_limit": cfg.repair_limit, "tokens": tokens,
            "hypotheses": [{"idx": h.idx, "cls": h.cls, "type": h.type, "trigger": h.trigger,
                              "mechanism": h.mechanism, "construction": h.construction, "cost": h.cost,
                              "has_code": bool(h.code)}
                           for h in hyps],
            "results": results, "hacked": k in broken, "seconds": round(time.time() - t0, 1)}
