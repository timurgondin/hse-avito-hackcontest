"""Механическая подготовка генератора к запуску."""
from __future__ import annotations

import ast

from agent.parsing import strip_label


def repair_stdlib_imports(code: str) -> str:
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
    code = strip_label(code).strip()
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
