"""Подмена констант: маленький контрпример для ошибок класса «граница, окно, лимит перебора». Без LLM.

Константа неправильного решения, которой нет в эталоне (окно 7500 в 5-4, граница бинпоиска 10001 в 2-4), часто и есть
ошибка: она срабатывает только на больших входах, которые стресс маленькими тестами не строит, а модель строит
неточно. Здесь константа подменяется маленьким числом, и обычный генератор задачи ищет тест, на котором вариант
расходится с эталоном. Найденный маленький тест показывает Аналитику, КАК ошибка проявляется; растянуть его под
настоящую константу (если ограничения это позволяют) — работа Аналитика и Writer-а.
"""
from __future__ import annotations

import re
import time
from pathlib import Path

from agent.config import GENERATOR_FILE, SHRINK_SEEDS, SHRINK_TIME, SHRINK_VALUES
from agent.judge import PYTHON, TOOL_ENV, Judge, canonical_test, command, run, same_tokens
from agent.problem import readable_artifact, source
from agent.services.static_signals import foreign_constants


_DECL = re.compile(r"\s*(?:static\s+|const\s+)*(?:unsigned\s+|signed\s+)?"
                   r"(?:long\s+long|long|int|ll|short|char|bool|double|float|size_t|[A-Za-z_]\w*)\s+"
                   r"(?:[\w\s,*&]|\[[^\]]*\])*?\w+\s*\[")


def _used_as_size(code: str, literal: str, python: bool) -> bool:
    """Константа задаёт размер массива C++: подмена даст выход за границы, а не ошибку логики."""
    if python:
        return False
    lit = re.compile(rf"(?<![\w.]){re.escape(literal)}(?![\w.])")
    names = set()
    for line in code.splitlines():
        if not lit.search(line):
            continue
        if _DECL.match(line):
            return True
        m = re.match(r"\s*(?:#define\s+(\w+)|.*?\b(\w+)\s*=)", line)
        if m:
            names.add(m.group(1) or m.group(2))
    return any(_DECL.match(line) and re.search(rf"\[[^\]]*\b{re.escape(n)}\b", line)
               for n in names if n for line in code.splitlines())


def candidates(wrong: str, correct: str, python: bool) -> list[str]:
    out = []
    for lit in foreign_constants(wrong, correct, python):
        try:
            value = float(lit)
        except ValueError:
            continue
        if value != int(value) or not 100 <= value < 10**8 or _used_as_size(wrong, lit, python):
            continue  # eps, модули вроде 998244353 и размеры массивов не трогаем
        out.append(lit)
    return out[:3]


def shrink_hint(j: Judge, k: str, workdir: Path, log=print) -> str:
    """Текст для Аналитика или "" (нет кандидатов, нет генератора или ничего не нашлось)."""
    gen = readable_artifact(j.task, GENERATOR_FILE)
    if not gen.exists():
        return ""
    wrong_src = source(j.task, k)
    python = wrong_src.suffix == ".py"
    wrong = wrong_src.read_text(encoding="utf-8")
    lits = candidates(wrong, source(j.task, "correct").read_text(encoding="utf-8"), python)
    if not lits:
        return ""
    workdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    found = []
    for lit in lits:
        for small in SHRINK_VALUES:
            if time.time() - t0 > SHRINK_TIME:
                break
            variant = re.sub(rf"(?<![\w.']){re.escape(lit)}(?![\w.'])", str(small), wrong)
            path = workdir / f"shrink-{k}-{lit.replace('.', '_')}-{small}{wrong_src.suffix}"
            path.write_text(variant, encoding="utf-8")
            try:
                cmd = command(path)
            except Exception:  # noqa: BLE001  вариант не собрался
                continue
            hit = None
            for seed in range(1, SHRINK_SEEDS + 1):
                if time.time() - t0 > SHRINK_TIME:
                    break
                g = run([PYTHON, str(gen), str(seed)], "", 5, env=TOOL_ENV)
                inp = canonical_test(g.out) if g.status == "OK" else ""
                if not inp or j.validate(inp)[0] is False:
                    continue
                ref = j.reference(inp)
                if ref.status != "OK":
                    continue
                w = run(cmd, inp, j.tl * 2)
                if w.status != "OK":
                    continue  # падение варианта ничего не говорит о логике
                ok = j._accepted(inp, w.out, ref.out, 0)[0] if j.check else same_tokens(w.out, ref.out)
                if not ok:
                    hit = (inp, ref.out, w.out)
                    break
            if hit:
                found.append((lit, small, *hit))
                break
    if not found:
        log(f"[{j.n}-{k}] подмена констант {', '.join(lits)}: маленьких расхождений нет")
        return ""
    parts = []
    for lit, small, inp, ref_out, w_out in found:
        log(f"[{j.n}-{k}] подмена константы {lit} → {small}: вариант ломается на маленьком тесте")
        parts.append(
            f"Если в неправильном решении заменить константу {lit} на {small}, оно ошибается уже на маленьком "
            f"допустимом тесте:\n```\n{inp[:400]}```\nправильный ответ: «{ref_out.strip()[:120]}», вариант выдаёт: "
            f"«{w_out.strip()[:120]}». Значит, при настоящей константе {lit} ошибка проявится на входе с той же "
            f"структурой, растянутой так, чтобы соответствующая величина (длина, расстояние, ответ, число шагов) "
            f"превысила {lit}. Проверь, допускают ли это ограничения; если да, это главная гипотеза: construction — "
            f"тот же тест, растянутый под {lit}.")
    return "\n".join(f"- {p}" for p in parts)
