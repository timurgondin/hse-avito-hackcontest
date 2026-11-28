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

ANALYST_TOKENS = 3000   # при 1500 ответ обрезался в 11 из 14 вызовов
WRITER_TOKENS = 5000
ONESHOT_TOKENS = 5000
SALVAGE_TOKENS = 800    # дозапрос «только гипотезы», если рассуждения съели лимит
# Writer просят генератор не дольше 2 с; 5 с — запас на нагрузку от параллельных задач. Сломанный генератор
# много времени не съест: execute() останавливает гипотезу после первой же ошибки генератора.
GEN_TIMEOUT = 5.0


@dataclass
class Hypothesis:
    idx: int
    cls: str         # edge / tle / overflow / precision / hash / logic / re / stress
    type: str        # WA / RE / TLE
    trigger: str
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
    invalid_why: str = ""
    bad_why: str = ""
    seconds: float = 0.0
    stop: str = ""


@dataclass
class Config:
    cot: bool = True
    experts: bool = True
    oneshot: bool = False
    n_hyp: int = 3
    max_tests: int = 200
    time_budget: float = 30.0
    workers: int = 4
    save: bool = True
    force_save: bool = False
    cross: bool = True


# ----------------------------------------------------------------- исполнитель

def route(cls: str, cfg: Config) -> dict:
    """Роутер: параметры прогона по классу гипотезы."""
    if cls == "tle":
        return {"max_tests": 3, "workers": 1, "time_budget": cfg.time_budget * 2}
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


def execute(j: Judge, code: str, name: str, primary: str | None, broken: set, workdir: Path, *,
            others: list[str], max_tests: int, time_budget: float, workers: int, save: bool, trust_wa: bool,
            force_save: bool | set[str] = False, first_seed: int = 1, hyp: Hypothesis | None = None,
            lock: threading.Lock | None = None) -> HypResult:
    """Гоняет генератор с seed = first_seed, ... пока цель не взломана или не кончились тесты/время.
    primary=None: стресс, цель = все решения из others."""
    gen = workdir / f"{name}.py"
    gen.write_text(_repair_stdlib_imports(code), encoding="utf-8")
    h = hyp or Hypothesis(0, "stress", "WA", "случайные маленькие тесты")
    res = HypResult(h.idx, h.cls, h.type, h.trigger)
    lock = lock or threading.Lock()
    seen: set[bytes] = set()
    seen_lock = threading.Lock()
    pending: dict[str, tuple[int, str, object]] = {}  # WA по checker'у: сохраним в конце, если checker не сбоил
    t0 = time.time()

    def keep(k: str, s: int, inp: str, v) -> None:
        """Взлом в workdir и в found/ (поверх старого теста, если пару атакуют заново). Вызывать под lock."""
        (workdir / f"hack-{j.n}-{k}.in").write_bytes(inp.encode())
        overwrite = force_save if isinstance(force_save, bool) else k in force_save
        saved = j.save(k, inp, force=overwrite) if save else None
        res.hacked[k] = {"verdict": v.verdict, "seed": s, "why": v.why[:200], "saved": str(saved) if saved else None}

    def one(seed: int, ks: list[str]):
        g = run([PYTHON, str(gen), str(seed)], "", GEN_TIMEOUT, env=TOOL_ENV)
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
            # наверняка дадут то же. Останавливаемся сразу, ошибка уйдёт в gen_error и в память следующего раунда.
            if res.gen_errors >= 1 and res.tests == 0:
                res.stop = "генератор падает"
                break
            if res.tests >= 20 and res.verdicts.get("INVALID", 0) == res.tests:
                res.stop = "все тесты невалидны"
                break
            if res.tests == 1 and res.dups >= 3:
                res.stop = "генератор не зависит от seed"
                break
            if res.dups >= 20 and res.dups > 3 * res.tests:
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
                    if k == stat_k:
                        res.verdicts[v.verdict] = res.verdicts.get(v.verdict, 0) + 1
                        if v.verdict == "OK" and not res.sample_ok:
                            res.sample_ok = inp[:400]
                        if v.verdict == "INVALID" and not res.invalid_why:
                            res.invalid_why = v.why[:200]
                        if v.verdict == "BAD_TEST" and not res.bad_why:
                            res.bad_why = v.why[:200]
                        if v.cpu is not None and v.cpu > res.max_cpu:
                            res.max_cpu, res.ref_cpu_at_max = v.cpu, v.ref_cpu or 0.0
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
    m = re.search(rf"\**{name}\**\s*:\s*\**\s*`?([^\n`*]+)", body, re.I)
    val = m.group(1).strip() if m else ""
    if allowed:
        low = val.lower()
        val = next((a for a in allowed if a.lower() in low), "")
    return val


def parse_hypotheses(text: str, with_code: bool) -> list[Hypothesis]:
    hyps = []
    # Модель иногда соблюдает формат, но пишет заголовок по-английски: не выбрасываем такой раунд.
    sections = _section(text, "Гипотеза") or _section(text, "Hypothesis")
    for _, body in sections:
        code = next((c for info, c in fenced(body) if info in ("python", "py", "python3", "")), "")
        if with_code and not code:
            continue
        if not with_code and not re.search(r"(class|type|trigger)\**\s*:", body, re.I):
            continue  # строка «Гипотеза ...» внутри рассуждений, а не заголовок
        hyps.append(Hypothesis(len(hyps) + 1, _field(body, "class", prompts.CLASSES) or "logic",
                               _field(body, "type", ("TLE", "WA", "RE")) or "WA", _field(body, "trigger"), code))
    if with_code and not hyps:  # формат не соблюдён: берём python-блоки, похожие на генераторы
        for info, code in fenced(text):
            if info.lower().startswith("py") and "sys.argv" in code:
                hyps.append(Hypothesis(len(hyps) + 1, "logic", "WA", "", code))
    return hyps


def format_memory(results: list[dict], tl: float) -> str:
    lines = []
    for r in results:
        head = f"- [{r['cls']}/{r['type']}] {r['trigger'] or 'без описания'}"
        if r["gen_errors"] and not r["tests"]:
            lines.append(f"{head} → генератор падает: {r['gen_error']}. Гипотеза НЕ ПРОВЕРЕНА: "
                         "исправь генератор и проверь ту же причину")
        elif r["tests"] and r["verdicts"].get("INVALID", 0) == r["tests"]:
            lines.append(f"{head} → все тесты нарушают ограничения: {r['invalid_why']}. Гипотеза НЕ ПРОВЕРЕНА: "
                         "построй допустимый тест для той же причины")
        elif r["bad_why"] and r["verdicts"].get("BAD_TEST", 0) * 2 >= r["tests"]:
            lines.append(f"{head} → правильное решение падает на этих тестах, значит они нарушают условие: {r['bad_why']}. "
                         "Гипотеза НЕ ПРОВЕРЕНА: исправь вход")
        elif r["verdicts"].get("CHECKER_ERROR", 0):
            lines.append(f"{head} → checker дал ошибку на {r['verdicts']['CHECKER_ERROR']} тестах; "
                         "WA здесь пока недостоверен, ищи только RE/TLE или другой класс ошибки")
        else:
            v = ", ".join(f"{k} {c}" for k, c in r["verdicts"].items())
            msg = f"{head} → {r['tests']} тестов, вердикты [{v}]"
            if r["tests"] <= 2 and r.get("dups", 0) >= 3:
                msg += " (генератор печатал один и тот же тест при любом seed, гипотеза толком не проверена)"
            if r["type"] == "TLE" or r["cls"] == "tle":
                msg += f"; максимум времени неправильного {r['max_cpu']:.2f} с (правильное {r['ref_cpu_at_max']:.2f} с) при TL {tl} с"
            if r["sample_ok"]:
                msg += f"; пример теста, где ответы совпали: {' / '.join(r['sample_ok'].strip().splitlines())[:200]}"
            lines.append(msg)
    return "\n".join(lines)


def _ctx(j: Judge, k: str) -> dict:
    return {"statement": statement(j.task), "correct": code_block(source(j.task, "correct")),
            "wrong": code_block(source(j.task, k))}


def analyst(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
    mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
    prompt = prompts.ANALYST.format(**_ctx(j, k), memory=mem, n_hyp=cfg.n_hyp,
                                    reasoning=prompts.REASONING_COT if cfg.cot else prompts.REASONING_NONE)
    msgs = [{"role": "user", "content": prompt}]
    text, usage = llm.ask(msgs, max_tokens=ANALYST_TOKENS, tag=tag)
    hyps = parse_hypotheses(text, with_code=False)[: cfg.n_hyp]
    if not hyps and usage.get("finish") == "length":  # рассуждения съели лимит: дозапрос только гипотез
        more = "Лимит ответа исчерпан. Без рассуждений выведи только гипотезы в требуемом формате (### Гипотеза, class, type, trigger)."
        text2, u2 = llm.ask(msgs + [{"role": "assistant", "content": text}, {"role": "user", "content": more}],
                            max_tokens=SALVAGE_TOKENS, tag=tag + " salvage")
        usage = {**usage, "total_tokens": usage.get("total_tokens", 0) + u2.get("total_tokens", 0), "salvage": True}
        text = text + "\n\n--- дозапрос ---\n" + text2
        hyps = parse_hypotheses(text2, with_code=False)[: cfg.n_hyp]
    if not hyps:  # формат не соблюдён: раунд уже оплачен, пусть Writer ищет малый контрпример; в памяти видно, что это фолбэк
        hyps = [Hypothesis(1, "logic", "WA", "аварийный поиск малого допустимого контрпримера")]
    return hyps, usage, text


def writer(j: Judge, k: str, hyps: list[Hypothesis], cfg: Config, tag: str) -> tuple[dict, str]:
    listing = "\n".join(f"{h.idx}. [{h.cls}/{h.type}] {h.trigger}" for h in hyps)
    experts = ""
    if cfg.experts:  # роутер: только эксперты классов, которые есть в гипотезах
        chosen = list(dict.fromkeys(h.cls for h in hyps if h.cls in prompts.EXPERTS))
        experts = prompts.EXPERTS_HEADER + "\n\n".join(prompts.EXPERTS[c] for c in chosen) + "\n"
    prompt = prompts.WRITER.format(**_ctx(j, k), hyps=listing, experts=experts)
    text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=WRITER_TOKENS, tag=tag)
    codes = {}
    sections = _section(text, "Генератор") or _section(text, "Generator")
    for n, body in sections:
        code = next((c for info, c in fenced(body) if info in ("python", "py", "python3", "")), "")
        if code:
            codes.setdefault(n, code)
    if not set(codes) & {h.idx for h in hyps}:  # без заголовков или нумерация не совпала: блоки по порядку
        blocks = [c for info, c in fenced(text) if info.lower().startswith("py") or info == ""]
        codes = {h.idx: c for h, c in zip(hyps, blocks)}
    for h in hyps:
        h.code = _strip_label(codes.get(h.idx, ""))
    return usage, text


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
    if cfg.oneshot:
        hyps, u, text = oneshot(j, k, memory, cfg, f"oneshot {base}")
        tokens += u.get("total_tokens", 0)
        (workdir / f"r{rnd}-oneshot.md").write_text(text, encoding="utf-8")
    else:
        hyps, u, text = analyst(j, k, memory, cfg, f"analyst {base}")
        tokens += u.get("total_tokens", 0)
        (workdir / f"r{rnd}-analyst.md").write_text(text, encoding="utf-8")
        if hyps:
            u2, text2 = writer(j, k, hyps, cfg, f"writer {base}")
            tokens += u2.get("total_tokens", 0)
            (workdir / f"r{rnd}-writer.md").write_text(text2, encoding="utf-8")

    others = (others if others is not None else [x for x in j.wrong if x != k]) if cfg.cross else []
    force_save = cfg.force_save if force_save is None else force_save
    results = []
    for h in hyps:
        if not h.code:
            log(f"{base}  гипотеза {h.idx} [{h.cls}/{h.type}]: нет генератора | {h.trigger[:70]}")
            continue
        p = route(h.cls if h.type != "TLE" else "tle", cfg)
        r = execute(j, h.code, f"r{rnd}-h{h.idx}", k, broken, workdir, others=others, save=cfg.save,
                    trust_wa=trust_wa, force_save=force_save, hyp=h, lock=lock, **p)
        rd = asdict(r)
        results.append(rd)
        memory.append({key: rd[key] for key in ("cls", "type", "trigger", "tests", "dups", "verdicts", "gen_errors",
                                                "gen_error", "sample_ok", "max_cpu", "ref_cpu_at_max",
                                                "invalid_why", "bad_why")})
        verd = ", ".join(f"{v} {c}" for v, c in sorted(r.verdicts.items(), key=lambda x: -x[1]))
        hacks = "  ".join(f"HACK {j.n}-{x} {d['verdict']}" for x, d in r.hacked.items())
        why = r.gen_error if r.gen_errors and not r.tests else r.stop
        log(f"{base}  гипотеза {h.idx} [{h.cls}/{h.type}] {r.tests:>3} тестов [{verd}] {r.seconds}s ({why})"
            f"  {hacks}  | {h.trigger[:70]}")
        if k in broken:
            break
    return {"task": j.n, "k": k, "round": rnd, "mode": "oneshot" if cfg.oneshot else "analyst+writer",
            "cot": cfg.cot, "experts": cfg.experts, "tokens": tokens,
            "hypotheses": [{"idx": h.idx, "cls": h.cls, "type": h.type, "trigger": h.trigger, "has_code": bool(h.code)}
                           for h in hyps],
            "results": results, "hacked": k in broken, "seconds": round(time.time() - t0, 1)}
