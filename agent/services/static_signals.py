"""Синтаксические подсказки по исходникам Python и C++."""
from __future__ import annotations

import ast
import re
from pathlib import Path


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

def static_signals(wrong_src: Path, correct_src: Path) -> str:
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
