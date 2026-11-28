"""Разбор блоков и полей ответов модели."""
from __future__ import annotations

import re

from agent import prompts
from agent.models import Hypothesis


_CODE_FENCE = re.compile(r"```([^\n`]*)\n(.*?)```", re.S)


def fenced(text: str) -> list[tuple[str, str]]:
    """Все блоки ``` в ответе модели: [(info-строка, код)]. Незакрытый последний блок тоже берём (ответ обрезан)."""
    blocks = _CODE_FENCE.findall(text)
    tail = re.search(r"```([^\n`]*)\n((?:(?!```).)*)$", text, re.S)
    if tail and text.count("```") % 2 == 1:
        blocks.append((tail.group(1), tail.group(2)))
    return [(info.strip().lower(), code) for info, code in blocks]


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

def strip_label(code: str) -> str:
    """Модель иногда пишет метку («generator 1») первой строкой кода вместо заголовка: убираем её."""
    lines = code.split("\n")
    first = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    if first is not None and re.fullmatch(r"\s*(?:#+\s*)?(?:gen|generator|генератор)[\s\d.:№]*", lines[first], re.I):
        return "\n".join(lines[first + 1:])
    return code

def extract_generator_code(text: str) -> str:
    """Берёт Python как из fenced-блока, так и из намеренно простого ответа Writer-а без Markdown."""
    blocks = [code for info, code in fenced(text) if info in ("python", "py", "python3", "")]
    if blocks:
        preferred = next((code for code in blocks if "sys.argv" in code or "print(" in code or ".write(" in code),
                         blocks[0])
        return strip_label(preferred)
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines)
                  if re.match(r"\s*(?:#!|from\s+[A-Za-z_]|import\s+[A-Za-z_]|def\s+[A-Za-z_]|[A-Za-z_]\w*\s*=)",
                              line)), None)
    return strip_label("\n".join(lines[start:])) if start is not None else ""


_KEYS = (("validator", "validator"), ("валидатор", "validator"), ("checker", "checker"), ("чекер", "checker"),
         ("generator", "gen"), ("генератор", "gen"), ("gen", "gen"))

_LABEL_LINE = re.compile(
    r"^\s*(?:#+\s*)?(?:\*\*)?\s*`?(validator|gen|generator|checker)(?:\.py)?`?(?:\*\*)?\s*:?\s*$", re.I
)

def _key(s: str) -> str | None:
    s = s.lower()
    for word, key in _KEYS:
        if re.search(rf"(?<![a-zа-я]){word}(?![a-zа-я])", s) or (word == "gen" and "gen.py" in s):
            return key
    return None

def _blocks(text: str) -> list[tuple[str | None, str]]:
    """Блоки кода с меткой. Метку ищем: в строке ```python <метка>, в заголовке перед блоком
    («### validator.py», «**Генератор:**»), в первой строке кода (модель иногда ставит её туда)."""
    found, prev = [], 0
    spans = [(m.start(), m.end(), m.group(1), m.group(2)) for m in _CODE_FENCE.finditer(text)]
    if text.count("```") % 2 == 1:  # последний блок не закрыт (ответ обрезан)
        last = text.rfind("```")
        tail = text[last + 3:]
        info, _, code = tail.partition("\n")
        spans.append((last, len(text), info, code))
    for start, end, info, code in spans:
        before = [ln for ln in text[prev:start].splitlines() if ln.strip()]
        prev = end
        label = _key(info.replace("python3", "").replace("python", "").replace("py ", " "))
        if label is None and before:
            label = _key(before[-1])
        lines = code.split("\n")
        first = next((i for i, ln in enumerate(lines) if ln.strip()), None)
        if first is not None and _LABEL_LINE.match(lines[first]):
            label = label or _key(lines[first])
            code = "\n".join(lines[first + 1:])  # голая метка в первой строке кода сломала бы его
        found.append((label, code))
    return found

def parse_spec(text: str) -> tuple[bool | None, str | None, str | None, str | None]:
    m = re.search(r"MULTIPLE_ANSWERS:\s*\**\s*`?(yes|no)", text, re.I)
    multi = None if not m else m.group(1).lower() == "yes"
    got: dict[str, str] = {}
    plain = []
    for label, code in _blocks(text):
        if label and label not in got:
            got[label] = code
        elif not label:
            plain.append(code)
    validator, gen, checker = got.get("validator"), got.get("gen"), got.get("checker")
    if validator is None and plain:          # меток нет совсем: порядок как в промпте
        validator = plain.pop(0)
    if gen is None and plain and "sys.argv" in plain[0]:
        gen = plain.pop(0)
    if checker is None and multi and plain:
        checker = plain.pop(0)
    return multi, validator, gen, checker


# Бейзлайн берёт только закрытые блоки и допускает обратную кавычку в info-строке.
BASELINE_FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)

def extract_test(text: str) -> str | None:
    """Последний блок ``` в ответе = тест. Пустые строки по краям убираем, перевод строки в конце ставим."""
    blocks = BASELINE_FENCE.findall(text)
    if not blocks:
        return None
    t = blocks[-1].strip("\n")
    return t + "\n" if t.strip() else None
