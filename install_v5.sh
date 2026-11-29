#!/usr/bin/env bash
# install_v5.sh — харнесс v5 поверх harness-v3 (99ef294) или поверх уже поставленного v4.
#
#   bash install_v5.sh              # из корня репы: доставит v4 (если его нет) и v5, затем быстрые тесты
#   bash install_v5.sh --no-tests
#
# v5 (разбор прогона runs/agent-20261129-141426):
#   1. Канонический текст теста: без пробелов в конце строк и без пустых строк в конце. 3-4 и 3-5 с лишней пустой
#      строкой получили «Некорректный тест», такие же 3-1..3-3 с одним \n засчитаны. pack чистит и старые found/.
#   2. checker без зависимости от раскладки: если checker отверг ответ эталона, судья пробует тот же ответ
#      «по токену в строке» и «в одну строку» (эталон задачи 4 печатает номера блоков в одну строку, checker ждал
#      по одному в строке → 412 CHECKER_ERROR, WA 4-1/4-2/4-3 не засчитаны). WA — только если ответ отвергнут во
#      всех раскладках, в которых принят эталон.
#   3. Промпты Spec и ремонта checker'а: разбирать вывод токенами, а не строками.
# Скрипт ничего не коммитит и не пушит.
set -euo pipefail
RUN_TESTS=1
for arg in "$@"; do
  case "$arg" in
    --no-tests) RUN_TESTS=0 ;;
    *) echo "неизвестный аргумент: $arg" >&2; exit 2 ;;
  esac
done
die() { echo "ОШИБКА: $*" >&2; exit 1; }
[ -d agent ] && [ -d .git ] || die "запусти из корня репы hse-avito-hackcontest"
V4=$(mktemp); V5=$(mktemp)
trap 'rm -f "$V4" "$V5"' EXIT
awk '/^__PAYLOAD_V4__$/{f=1;next} /^__PAYLOAD_V5__$/{f=0} f' "$0" > "$V4"
awk 'f{print} /^__PAYLOAD_V5__$/{f=1}' "$0" > "$V5"
if git apply --reverse --check "$V5" 2>/dev/null; then
  echo "v5 уже стоит, ничего не делаю"
else
  if git apply --check "$V4" 2>/dev/null; then
    git apply "$V4"; echo "v4 применён"
  fi
  git apply --check "$V5" || die "v5 не ложится: в agent/ или tests/ свои правки? git status"
  git apply "$V5"; echo "v5 применён (не закоммичен)."
fi
if [ "$RUN_TESTS" = 1 ]; then
  if python -c "import pytest" 2>/dev/null; then
    python -m pytest -q -m "not slow" || die "быстрые тесты упали, пришли вывод"
  else
    echo "pytest не установлен: pip install -r requirements-dev.txt"
  fi
fi
exit 0
__PAYLOAD_V4__
diff --git a/.gitignore b/.gitignore
index 31ab067..ba328ed 100644
--- a/.gitignore
+++ b/.gitignore
@@ -5,3 +5,5 @@ runs/memory/
 *.zip
 build/
 runs/**/hack-*.in*
+validator.nosize.py
+gen.rejected.py
diff --git a/COMMANDS.md b/COMMANDS.md
index ce94ed5..111176f 100644
--- a/COMMANDS.md
+++ b/COMMANDS.md
@@ -69,11 +69,12 @@ python -m agent.run --help

 | Флаг | Значение |
 |---|---|
-| `--budget N` | Максимум фактически учтённых токенов на задачу в текущем запуске. По умолчанию `60000`. Достигнув его, агент прекращает новые целевые раунды по этой задаче. Значение `0` фактически не позволит пройти проверку лимита, поэтому для отключения общего ограничения предназначен `--total-budget 0`. |
-| `--total-budget N` | Общий лимит токенов текущего запуска по всем задачам. По умолчанию `80000`; `0` отключает общий лимит. |
+| `--budget N` | Максимум фактически учтённых токенов на задачу в текущем запуске. По умолчанию `0`: лимита на задачу нет, действует только общий. Достигнув его, агент прекращает новые целевые раунды по этой задаче (в таблице статус `бюджет`). |
+| `--total-budget N` | Общий лимит токенов текущего запуска по всем задачам. По умолчанию `500000`; `0` отключает общий лимит. |
 | `--round-reserve N` | Сколько токенов заранее резервировать под целевой раунд, чтобы параллельные задачи не превысили общий бюджет. По умолчанию `18000`. Это именно резерв для допуска к раунду, а не фактический расход. |
 | `--spec-reserve N` | Резерв для некэшированной Spec-фазы одной задачи. По умолчанию `25000`. Если Spec уже закэширован и не задан `--respec`, резерв не нужен. |
-| `--parallel N` | Число задач, одновременно обрабатываемых оркестратором. По умолчанию `3`. |
+| `--parallel N` | Число задач, одновременно обрабатываемых оркестратором. По умолчанию `5`. |
+| `--deadline MIN` | Через сколько минут от старта не начинать новые LLM-раунды. По умолчанию `22`; идущие раунды доигрывают гипотезы ещё до 3 минут, поэтому весь запуск укладывается в 30 минут закрытого теста. `0` = без ограничения. |
 | `-j N`, `--workers N` | Число потоков проверки тестов внутри задачи. По умолчанию `0`: количество вычисляется автоматически из числа ядер и параллельных задач, но не меньше двух. |

 Все четыре параметра токенного бюджета/резервов (`--budget`, `--total-budget`, `--round-reserve`, `--spec-reserve`) и `--repair-limit` должны быть неотрицательными.
diff --git a/README.md b/README.md
index d2d5051..74dfd15 100644
--- a/README.md
+++ b/README.md
@@ -15,10 +15,18 @@ cp .env.example .env

 Укажите командный ключ в `TEAM_API_KEY` в файле `.env`. [Образец окружения](.env.example)

+**Одна команда для новых задач.** Положите задачи в папку той же раскладки (`<папка>/N/statement.md`,
+`N-correct.*`, `N-1.*` … `N-5.*`) и запустите:
+
 ```sh
-python -m agent
+python -m agent --problems <папка>
 ```

+Настройки по умолчанию рассчитаны на закрытый тест: все задачи параллельно, общий бюджет 500 000 токенов,
+новые раунды не начинаются после 22 минут (`--deadline`), весь запуск укладывается в 30 минут. Контртесты
+появятся в `<папка>/N/found/N-K.in`, архив для сдачи: `python -m agent.pack --problems <папка>`.
+Для онлайн-задач из `problems/` флаг `--problems` не нужен: `python -m agent`.
+
 Прогон сохраняет подтверждённые контртесты в `problems/N/found/`. После прогона `python -m agent.pack` собирает из них `submit.zip`.

 Автоотправка: `SUBMIT_CMD='<команда client.py> {zip}' python -m agent --submit` отправляет новые тесты после фазы 0 и после каждого раунда, не чаще раза в 30 секунд. Точную команду `client.py` система показывает в кабинете во время соревнования. `python -m agent.submit` отправляет накопленное один раз. Перед упаковкой тесты без статуса accepted проверяются validator.py задачи.
diff --git a/agent/agents/analyst.py b/agent/agents/analyst.py
index 49a54ab..c2cd6ab 100644
--- a/agent/agents/analyst.py
+++ b/agent/agents/analyst.py
@@ -75,11 +75,12 @@ def format_memory(results: list[dict], tl: float) -> str:
     return "\n".join(lines)

 def complete_hypothesis(h: Hypothesis) -> bool:
-    """Нельзя тратить Writer-вызов на ответ аналитика без конструкции входа."""
-    required = (h.trigger, h.mechanism, h.construction)
-    if not all(x and not x.lower().startswith("не указан") for x in required):
-        return False
-    return h.type != "TLE" or bool(h.cost and not h.cost.lower().startswith("не указан"))
+    """Нельзя тратить Writer-вызов на ответ аналитика без конструкции входа.
+
+    Нужны trigger и construction: по ним Writer строит вход. Без mechanism и cost гипотеза всё ещё проверяема;
+    раньше их отсутствие (ответ обрезан на второй гипотезе) выкидывало 14 гипотез за прогон финала."""
+    required = (h.trigger, h.construction)
+    return all(x and not x.lower().startswith("не указан") for x in required)

 def analyst(j: Judge, k: str, memory: list[dict], cfg: Config, tag: str) -> tuple[list[Hypothesis], dict, str]:
     mem = prompts.MEMORY.format(items=format_memory(memory, j.tl)) if memory else ""
diff --git a/agent/agents/generator.py b/agent/agents/generator.py
index 1f4ff94..bd4b977 100644
--- a/agent/agents/generator.py
+++ b/agent/agents/generator.py
@@ -4,7 +4,8 @@ from __future__ import annotations
 from agent import llm, prompts
 from agent.agents.analyst import format_hypothesis, format_memory
 from agent.agents.context import context, generator_context
-from agent.config import GENERATOR_TEMPERATURE, ONESHOT_TOKENS, REPAIR_TOKENS, WRITER_TOKENS, Config
+from agent.config import (GENERATOR_TEMPERATURE, ONESHOT_TOKENS, REPAIR_TOKENS, REPAIR_VALIDATOR_CHARS,
+                          WRITER_TOKENS, Config)
 from agent.judge import Judge
 from agent.models import Hypothesis, HypResult
 from agent.parsing import extract_generator_code, parse_hypotheses, strip_label
@@ -28,11 +29,16 @@ def repair_feedback(r: HypResult, j: Judge) -> str:
         f"размер самого медленного входа: {r.best_input_bytes} байт; максимум среди входов: {r.max_input_bytes} байт",
         f"подтверждённых TLE-серий: {r.tle_confirmed}; проверочных запусков: {r.tle_checks}; "
         f"validator: {r.invalid_why or 'принимал'}",
-    ))
+    )) + (f"\nначало отклонённого валидатором теста:\n```\n{r.invalid_sample}\n```" if r.invalid_sample else "")

 def repair_generator(j: Judge, k: str, h: Hypothesis, feedback: str, tag: str) -> tuple[str, dict, str]:
     """Один короткий повтор Writer-а для той же причины, без пересылки его многотысячестрокового мусора."""
-    prompt = prompts.GENERATOR_REPAIR.format(**generator_context(j), hypothesis=format_hypothesis(h), feedback=feedback)
+    validator = ""
+    if "валид" in feedback and j.validator is not None:  # тест отклонён: точные правила входа важнее пересказа условия
+        code = j.validator.read_text(encoding="utf-8")[:REPAIR_VALIDATOR_CHARS]
+        validator = f"\n## validator.py, который проверяет каждый тест\n```python\n{code}\n```\n"
+    prompt = prompts.GENERATOR_REPAIR.format(**generator_context(j), hypothesis=format_hypothesis(h),
+                                             feedback=feedback, validator=validator)
     text, usage = llm.ask([{"role": "user", "content": prompt}], max_tokens=REPAIR_TOKENS,
                           temperature=GENERATOR_TEMPERATURE, tag=tag)
     return extract_generator_code(text), usage, text
diff --git a/agent/agents/spec.py b/agent/agents/spec.py
index 2c8e0c0..470adc3 100644
--- a/agent/agents/spec.py
+++ b/agent/agents/spec.py
@@ -5,11 +5,15 @@ import json
 from pathlib import Path

 from agent import llm, prompts
-from agent.config import CHECKER_FILE, GENERATOR_FILE, SPEC_FILE, SPEC_MAX_REPAIRS, SPEC_TOKENS, VALIDATOR_FILE
+from agent.config import (CHECKER_FILE, CHECKER_REPAIR_TOKENS, GENERATOR_FILE, SPEC_FILE, SPEC_MAX_REPAIRS,
+                          SPEC_TOKENS, VALIDATOR_FILE)
 from agent.logger import console
-from agent.parsing import parse_spec as parse
+from agent.parsing import _blocks, parse_spec as parse
 from agent.problem import artifact_path, readable_artifact, statement
-from agent.services.spec_check import check_gen, selfcheck
+from agent.services.spec_check import PADDED_PROBLEM, _load_check, check_gen, selfcheck
+
+CASE_CHARS = 1500
+SPEC_SOFT_REPAIRS = 1


 def build(task: Path, force: bool = False, log=console) -> dict:
@@ -25,6 +29,7 @@ def build(task: Path, force: bool = False, log=console) -> dict:
     msgs = [{"role": "user", "content": prompts.SPEC.format(statement=statement(task))}]
     tokens, multi, vcode, gcode, ccode = 0, None, None, None, None
     vp, gp, cp = ["не запускали"], [], []
+    best: dict[str, str] = {}  # последняя версия каждого файла, прошедшая самопроверку: починка может сломать
     for attempt in range(1 + SPEC_MAX_REPAIRS):
         text, usage = llm.ask(msgs, max_tokens=SPEC_TOKENS, tag=f"spec {task.name} #{attempt}")
         tokens += usage.get("total_tokens", 0)
@@ -33,19 +38,38 @@ def build(task: Path, force: bool = False, log=console) -> dict:
         # при починке модель может прислать только исправленные блоки
         vcode, gcode, ccode = v or vcode, g or gcode, c or ccode
         vp, cp = selfcheck(task, multi, vcode, ccode)
-        gp, cp_gen = check_gen(task, gcode, vcode if not vp else None, ccode if not cp else None)
+        vsoft = [p for p in vp if p.startswith(PADDED_PROBLEM)]
+        vp = [p for p in vp if not p.startswith(PADDED_PROBLEM)]
+        gp, gsoft, cp_gen = check_gen(task, gcode, vcode if not vp else None, ccode if not cp else None)
+        gsoft = vsoft + gsoft
         cp += cp_gen
+        if not vp and vcode:
+            best["validator"] = vcode
+        if not gp and gcode and not vp:
+            best["gen"] = gcode
+        if not cp and ccode:
+            best["checker"] = ccode
         ok = lambda probs: "ok" if not probs else "FAIL"  # noqa: E731
-        log(f"[{task.name}] spec #{attempt}: multi={multi} validator={ok(vp)} gen={ok(gp)} "
+        log(f"[{task.name}] spec #{attempt}: multi={multi} validator={ok(vp)} "
+            f"gen={ok(gp)}{' (замечания)' if gsoft and not gp else ''} "
             f"checker={'нет' if ccode is None and not cp else ok(cp)} ({usage.get('total_tokens', 0)} ток.)")
-        if not vp and not gp and not cp:
-            break
+        if not vp and not gp and not cp and (not gsoft or attempt >= SPEC_SOFT_REPAIRS):
+            break  # замечания чиним не больше одного раза: Spec-ответ длинный, а время запуска ограничено
         msgs += [{"role": "assistant", "content": text},
                  {"role": "user", "content": prompts.SPEC_REPAIR.format(
-                     problems="\n".join(f"- {p}" for p in vp + gp + cp))}]
+                     problems="\n".join(f"- {p}" for p in vp + gp + gsoft + cp))}]
+    # Берём годную версию, даже если последняя починка её сломала.
+    if vp and "validator" in best:
+        vcode, vp = best["validator"], []
+    if gp and "gen" in best:
+        gcode, gp = best["gen"], []
+    if cp and "checker" in best:
+        ccode, cp = best["checker"], []

     for name in (VALIDATOR_FILE, GENERATOR_FILE, CHECKER_FILE):
         artifact_path(task, name).unlink(missing_ok=True)
+    if gcode is not None and gp:  # для разбора: почему задача осталась без стресса
+        artifact_path(task, "gen.rejected.py").write_text(gcode, encoding="utf-8")
     has_v = vcode is not None and not vp
     has_g = gcode is not None and not gp
     has_c = ccode is not None and not cp
@@ -57,7 +81,7 @@ def build(task: Path, force: bool = False, log=console) -> dict:
         artifact_path(task, CHECKER_FILE).write_text(ccode, encoding="utf-8")
     need_checker = bool(multi) or any("отличается" in p for p in cp)
     meta = {"multi": need_checker, "validator": has_v, "gen": has_g, "checker": has_c,
-            "problems": vp + gp + cp}
+            "problems": vp + gp + cp, "notes": gsoft}
     meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
     if vp:
         log(f"[{task.name}] ВНИМАНИЕ: валидатор не прошёл самопроверку, тесты не будут проверяться на ограничения")
@@ -66,3 +90,64 @@ def build(task: Path, force: bool = False, log=console) -> dict:
     if need_checker and not has_c:
         log(f"[{task.name}] ВНИМАНИЕ: ответ неединственный, а checker'а нет: WA засчитывать не будем, только RE/TLE")
     return {**meta, "tokens": tokens, "cached": False}
+
+
+def _check_candidate(task: Path, ccode: str, cases: list[tuple[str, str]]) -> list[str]:
+    """Проблемы нового checker'а: примеры условия (как в Spec) и тесты, где старый отверг вывод эталона."""
+    _, problems = selfcheck(task, True, None, ccode)
+    try:
+        check = _load_check(ccode)
+    except Exception as e:  # noqa: BLE001
+        return problems + [f"checker не загружается: {type(e).__name__}: {e}"]
+    for i, (inp, ref) in enumerate(cases, 1):
+        for cand, want in ((ref, True), ("", False)):
+            try:
+                got = bool(check(inp, cand, ref))
+            except Exception as e:  # noqa: BLE001
+                got = False if not want else f"исключение {type(e).__name__}: {e}"
+            if got is not want:
+                what = "вывод правильного решения" if cand else "пустой вывод"
+                problems.append(f"на тесте {i}: {what} дал {got}, а должен {want}")
+    return [p for p in problems if "нет блока" not in p]
+
+
+def _format_cases(cases: list[tuple[str, str]]) -> str:
+    return "\n\n".join(f"### Тест {i}\n```\n{inp[:CASE_CHARS]}```\nВывод эталона (верный):\n```\n{ref[:CASE_CHARS]}```"
+                       for i, (inp, ref) in enumerate(sorted(cases, key=lambda c: len(c[0]))[:3], 1))
+
+
+def repair_checker(task: Path, cases: list[tuple[str, str]], log=console) -> tuple[str | None, int]:
+    """Чинит checker, который отверг вывод эталона во время прогона. (новый код или None, токены).
+
+    Новый checker обязан принять вывод эталона на примерах и на всех этих тестах и отвергнуть пустой вывод. Только
+    тогда он заменяет artifacts/checker.py, а checker_rev в spec.json растёт: старые CHECKER_ERROR в памяти раундов
+    к нему больше не относятся."""
+    path = readable_artifact(task, CHECKER_FILE)
+    if not path.exists() or not cases:
+        return None, 0
+    old = path.read_text(encoding="utf-8")
+    msgs = [{"role": "user", "content": prompts.CHECKER_REPAIR.format(
+        statement=statement(task), checker=old, cases=_format_cases(cases))}]
+    tokens = 0
+    for attempt in range(2):
+        text, usage = llm.ask(msgs, max_tokens=CHECKER_REPAIR_TOKENS, tag=f"checker {task.name} #{attempt}")
+        tokens += usage.get("total_tokens", 0)
+        _, _, _, ccode = parse(text)
+        if ccode is None:
+            blocks = [code for _, code in _blocks(text)]
+            ccode = blocks[-1] if blocks else None
+        problems = _check_candidate(task, ccode, cases) if ccode else ["нет блока ```python с checker"]
+        log(f"[{task.name}] ремонт checker #{attempt}: {'ok' if not problems else 'FAIL: ' + problems[0][:120]}")
+        if not problems:
+            path.write_text(ccode, encoding="utf-8")
+            meta_path = readable_artifact(task, SPEC_FILE)
+            meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
+            meta["checker_rev"] = int(meta.get("checker_rev", 0)) + 1
+            meta["checker"] = True
+            meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
+            return ccode, tokens
+        msgs += [{"role": "assistant", "content": text},
+                 {"role": "user", "content": "Проверка нового checker'а нашла проблемы:\n"
+                                             + "\n".join(f"- {p}" for p in problems[:5])
+                                             + "\nИсправь и выведи `### checker.py` с полным кодом."}]
+    return None, tokens
diff --git a/agent/config.py b/agent/config.py
index 53921cf..aa4958e 100644
--- a/agent/config.py
+++ b/agent/config.py
@@ -5,10 +5,12 @@ import sys
 from dataclasses import dataclass
 from pathlib import Path

-ANALYST_TOKENS = 2000   # короткие структурированные гипотезы без длинного CoT; при 1400 вторая гипотеза часто обрывалась без construction/cost
+ANALYST_TOKENS = 2600   # короткие структурированные гипотезы без длинного CoT; при 1400 вторая гипотеза часто обрывалась без construction/cost
 CRITIC_TOKENS = 1200    # дополнительный, выключенный по умолчанию режим проверки
-WRITER_TOKENS = 1500    # один компактный генератор за вызов
-REPAIR_TOKENS = 1100    # только восстановление исполняемого генератора, без повторного анализа
+WRITER_TOKENS = 2500    # один генератор; при 1500 модель рассуждала в комментариях и обрезалась (12 раз за финал)
+REPAIR_TOKENS = 2000    # только восстановление исполняемого генератора, без повторного анализа
+REPAIR_VALIDATOR_CHARS = 4000  # validator.py в промпте ремонта, если тесты были недопустимы
+INVALID_SAMPLE_CHARS = 300
 ONESHOT_TOKENS = 5000
 SALVAGE_TOKENS = 650    # дозапрос «только гипотезы», если ответ неполный
 # Writer просят генератор не дольше 2 с; 5 с — запас на нагрузку от параллельных задач. Сломанный генератор
@@ -30,7 +32,7 @@ MUTATE_BASE_TIMEOUT = 4      # базовый генератор внутри о
 # часовую квоту, пока ни одна ещё не отчиталась о расходе.
 ROUND_TOKEN_RESERVE = 18_000
 SPEC_TOKEN_RESERVE = 25_000
-DEFAULT_TOTAL_BUDGET = 80_000
+DEFAULT_TOTAL_BUDGET = 500_000   # финал: 435k за 20 мин без отказов квоты


 # Артефакты и логи.
@@ -56,8 +58,12 @@ DEFAULT_TESTS = 200
 DEFAULT_TEST_TIME = 30.0
 DEFAULT_STRESS_TESTS = 3000
 DEFAULT_STRESS_TIME = 60.0
-DEFAULT_TASK_BUDGET = 60_000
-DEFAULT_PARALLEL = 3
+DEFAULT_TASK_BUDGET = 0         # без лимита на задачу: раунды идут вширь, общий бюджет делит сам
+DEFAULT_PARALLEL = 5            # задачи параллельно: раунд почти целиком ждёт ответов LLM
+# Закрытый тест: все задачи не дольше 30 минут. После DEADLINE новые раунды не начинаются; идущий раунд
+# доигрывает гипотезы до DEADLINE + ROUND_GRACE, дальше пропускает их (финал: раунд пары до 3.6 мин).
+DEFAULT_DEADLINE_MIN = 22.0
+ROUND_GRACE_MIN = 3.0
 DEFAULT_WORKERS = 0
 DEFAULT_CONFIG_WORKERS = 4
 DEFAULT_REPAIR_LIMIT = 1
@@ -78,18 +84,29 @@ GENERATOR_TEMPERATURE = 0
 SPEC_MAX_REPAIRS = 2
 SPEC_TOKENS = 6000
 SPEC_GEN_SEEDS = 30
-SPEC_MIN_UNIQUE = SPEC_GEN_SEEDS * 2 // 3
+SPEC_MIN_UNIQUE_SHARE = 2 / 3   # разных тестов среди годных seed
 # Сколько seed из SPEC_GEN_SEEDS генератору можно провалить (упал, пустой вывод, тест не прошёл валидатор или
-# уронил эталон). Без допуска один неудачный seed выкидывал генератор, и задача оставалась без стресса и мутаций;
-# плохие seed стресс и так отсеет вердиктами.
-SPEC_GEN_MAX_BAD = SPEC_GEN_SEEDS // 10
+# уронил эталон). Плохие seed стресс и так отсеет валидатором, а без генератора задача теряет стресс и мутации:
+# на финале так остались без генератора задачи 1, 3, 4 (4+ плохих seed из 30 при допуске 3). Теперь генератор
+# годен, если хотя бы треть seed даёт годный тест; остальное уходит модели как замечание.
+SPEC_GEN_MAX_BAD = SPEC_GEN_SEEDS * 2 // 3
+SPEC_GEN_MIN_GOOD = SPEC_GEN_SEEDS // 3
+SPEC_GEN_FIRST_FAIL = 6         # первые 6 seed все плохие: генератор сломан, дальше не гоняем
+SPEC_GEN_MAX_MEDIAN_BYTES = 2000  # медиана размера теста генератора; больше = замечание «тесты крупные»
+SPEC_PADDED_BYTES = 2_000_000   # пример + столько пробелов: ловит выдуманный валидатором лимит размера входа
 SPEC_CHECK_TIMEOUT = 10
+# Ремонт checker'а во время прогона: если checker отверг вывод эталона, WA задачи не засчитываются. На финале так
+# пропали WA по 4-1 и 4-2 (checker задачи 4 требовал пересечения блоков по объёму вместо касания).
+CHECKER_FAILURES_KEPT = 5
+CHECKER_MAX_REPAIRS = 2       # попыток ремонта на задачу за запуск
+CHECKER_REPAIR_TOKENS = 3000
+CHECKER_REPAIR_RESERVE = 12_000

 # Маршрутизация и досрочное завершение гипотезы.
 TLE_MAX_TESTS = 5
 TLE_WORKERS = 1
 TLE_TIME_FACTOR = 2
-SEARCH_MAX_TESTS = 40
+SEARCH_MAX_TESTS = 200   # генераторы гипотез теперь случайно ищут по семейству маленьких входов
 SEARCH_TIME_FACTOR = 1.5
 INVALID_STOP_TESTS = 20
 SINGLE_TEST_DUP_LIMIT = 3
@@ -131,6 +148,7 @@ class Config:
     repair_limit: int = DEFAULT_REPAIR_LIMIT  # не больше одного дополнительного LLM-вызова на раунд
     mutate: bool = True
     mutate_time: float = MUTATE_ROUND_TIME
+    hard_stop: float = 0.0  # time.time(), после которого раунд не начинает новые гипотезы (0 = нет)


 def default_cxx() -> str:
diff --git a/agent/judge/core.py b/agent/judge/core.py
index 101e68f..1cbcc1e 100644
--- a/agent/judge/core.py
+++ b/agent/judge/core.py
@@ -1,18 +1,29 @@
 """Валидность входа, сравнение ответов и вердикты для решений одной задачи."""
 from __future__ import annotations

+import ast
 import importlib.util
+import json
+import re
 import signal
 import sys
 from dataclasses import dataclass
 from pathlib import Path

-from agent.config import (CHECKER_FILE, CORRECT_TL, JUDGE_TLE_REPEATS, OUT_LIMIT, TLE_REF_MAX,
-                          VALIDATOR_FILE, VALIDATOR_TIMEOUT, WRONG_TL)
+from agent.config import (CHECKER_FAILURES_KEPT, CHECKER_FILE, CORRECT_TL, JUDGE_TLE_REPEATS, OUT_LIMIT, SPEC_FILE,
+                          TLE_REF_MAX, VALIDATOR_FILE, VALIDATOR_TIMEOUT, WRONG_TL)
 from agent.problem import found_test, input_limit, limits, readable_artifact, solution_files
 from .sandbox import HACKS, PYTHON, TLE_MARGIN, TOOL_ENV, Run, command, last_line, run, same_tokens


+# Причина отказа валидатора, которая говорит о размере всего входа, а не о величине из условия.
+_SIZE_REASON = re.compile(r"input[ _-]?(?:size|too|is too|exceed)|size[ _-]?(?:exceed|limit)|too (?:large|long|big)|"
+                          r"\b(?:\d+\s*)?(?:MB|Mb|KB|МБ|Мб|КБ)\b|bytes?\b|байт|мегабайт|размер входа|размер ввода",
+                          re.I)
+SIZE_REJECT_MIN_BYTES = 200_000
+NOSIZE_VALIDATOR = "validator.nosize.py"  # копия без выдуманного лимита размера входа
+
+
 def validate_input(inp: str, max_input: int | None, validator: Path | None) -> tuple[bool | None, str]:
     """(годен ли вход, почему). None — валидатора нет. Решения не нужны, поэтому этим пользуется и pack."""
     # Лимит размера проверяем сами: модель в validator.py его пропускает («это не формат»).
@@ -22,17 +33,93 @@ def validate_input(inp: str, max_input: int | None, validator: Path | None) -> t
     if not validator:
         return None, ""
     r = run([PYTHON, str(validator.resolve())], inp, VALIDATOR_TIMEOUT, env=TOOL_ENV)
+    why = (r.err or r.out).strip()[-300:]
+    if r.code != 0 and max_input is None and size > SIZE_REJECT_MIN_BYTES and _SIZE_REASON.search(why):
+        # Валидатор от модели выдумал лимит размера входа («1 MB»), которого в условии нет: на финале так стали
+        # INVALID все максимальные тесты задач 1, 3, 4. Лимит из условия проверен выше; остальное не проверено.
+        return None, f"validator ограничил размер входа, а в условии лимита нет ({why[:80]}): вход не проверен"
     if r.status == "TLE":
         # Валидаторы от модели часто проверяют гарантии попарно, за O(N^2): на максимальном входе они не успевают,
         # и без этого все TLE-тесты задачи стали бы INVALID. Такой вход считаем непроверенным, как без валидатора;
         # эталон всё равно обязан уложиться в лимиты (BAD_TEST), а взлом помечается valid=None.
         return None, f"validator не успел за {VALIDATOR_TIMEOUT:g} с: вход не проверен"
-    return r.code == 0, (r.err or r.out).strip()[-300:]
+    return r.code == 0, why
+
+
+def _stdin_names(tree: ast.AST) -> set[str]:
+    """Имена переменных, которым присвоен весь stdin: data = sys.stdin.read() и т.п."""
+    names: set[str] = set()
+    for _ in range(3):  # encoded = data.encode() тоже весь вход
+        for node in ast.walk(tree):
+            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
+                src = ast.unparse(node.value.func)
+                if (src.endswith(("stdin.read", "stdin.buffer.read")) or src == "open(0).read"
+                        or (src.endswith(".encode") and src[:-len(".encode")] in names)):
+                    names.update(t.id for t in node.targets if isinstance(t, ast.Name))
+    return names
+
+
+def _big_number(node: ast.AST) -> bool:
+    """В выражении есть число от 10^4 (1_000_000, 1024 * 1024, 10**6) или именованная константа."""
+    for sub in ast.walk(node):
+        if isinstance(sub, ast.Name) and sub.id.isupper():
+            return True
+        if isinstance(sub, (ast.Constant, ast.BinOp)):
+            try:
+                value = eval(compile(ast.Expression(sub), "<size>", "eval"), {"__builtins__": {}})  # noqa: S307
+            except Exception:  # noqa: BLE001
+                continue
+            if isinstance(value, (int, float)) and value >= 10**4:
+                return True
+    return False
+
+
+def strip_size_checks(code: str) -> str | None:
+    """Убирает из валидатора проверку размера всего входа (if/assert с len(data) и большим числом).
+
+    None — таких проверок нет или код не разбирается. Нужен, когда в условии лимита размера нет, а модель его
+    выдумала: тогда остальные проверки валидатора на максимальном тесте всё ещё работают."""
+    try:
+        tree = ast.parse(code)
+    except SyntaxError:
+        return None
+    names = _stdin_names(tree)
+    if not names:
+        return None
+
+    def size_test(test: ast.AST) -> bool:
+        for call in ast.walk(test):
+            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "len"
+                    and call.args):
+                continue
+            arg = call.args[0]
+            if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute) and arg.func.attr == "encode":
+                arg = arg.func.value
+            if isinstance(arg, ast.Name) and arg.id in names and _big_number(test):
+                return True
+        return False
+
+    changed = False
+    for node in ast.walk(tree):
+        if isinstance(node, ast.If) and size_test(node.test):
+            node.test, changed = ast.Constant(False), True
+        elif isinstance(node, ast.Assert) and size_test(node.test):
+            node.test, changed = ast.Constant(True), True
+    return ast.unparse(tree) + "\n" if changed else None


 def task_validator(task: Path) -> Path | None:
     validator = readable_artifact(task, VALIDATOR_FILE)
-    return validator if validator.exists() else None
+    if not validator.exists():
+        return None
+    if input_limit(task) is None:
+        stripped = strip_size_checks(validator.read_text(encoding="utf-8"))
+        if stripped:
+            copy = validator.with_name(NOSIZE_VALIDATOR)
+            if not copy.exists() or copy.read_text(encoding="utf-8") != stripped:
+                copy.write_text(stripped, encoding="utf-8")
+            return copy
+    return validator


 @dataclass
@@ -68,12 +155,39 @@ class Judge:
                 print(f"[judge] {srcs[k].name} не собрался, пропускаю:\n{e}", file=sys.stderr)
         self.validator = task_validator(self.task)
         self.check = self._load_checker()
+        # Тесты, на которых checker отверг вывод эталона: по ним оркестратор чинит checker (самые маленькие).
+        self.checker_failures: list[tuple[str, str]] = []
+        self.checker_rev = self._checker_rev()
+
+    def _checker_rev(self) -> int:
+        """Номер версии checker'а из spec.json: память раундов не должна винить исправленный checker."""
+        meta = readable_artifact(self.task, SPEC_FILE)
+        try:
+            return int(json.loads(meta.read_text()).get("checker_rev", 0)) if meta.exists() else 0
+        except (ValueError, OSError):
+            return 0
+
+    def reload_checker(self) -> None:
+        self.check = self._load_checker()
+        self.checker_failures = []
+        self.checker_rev = self._checker_rev()
+
+    def _note_checker_failure(self, inp: str, ref_out: str) -> None:
+        fails = self.checker_failures
+        if any(x == inp for x, _ in fails):
+            return
+        if len(fails) < CHECKER_FAILURES_KEPT:
+            fails.append((inp, ref_out))
+        else:
+            worst = max(range(len(fails)), key=lambda i: len(fails[i][0]))
+            if len(inp) < len(fails[worst][0]):
+                fails[worst] = (inp, ref_out)

     def _load_checker(self):
         path = readable_artifact(self.task, CHECKER_FILE)
         if not path.exists():
             return None
-        spec = importlib.util.spec_from_file_location(f"checker_{self.n}", path)
+        spec = importlib.util.spec_from_file_location(f"checker_{self.n}_{path.stat().st_mtime_ns}", path)
         mod = importlib.util.module_from_spec(spec)
         spec.loader.exec_module(mod)
         return mod.check
@@ -110,6 +224,7 @@ class Judge:
             except Exception as e:  # noqa: BLE001
                 ok, bad = False, f"{type(e).__name__}: {e}"
             if not ok:
+                self._note_checker_failure(inp, ref.out)
                 why = f"checker отверг вывод эталона {bad or ''}".strip()
                 return {k: Verdict("CHECKER_ERROR", why, ref_cpu=ref.cpu, valid=valid) for k in ks}

diff --git a/agent/models.py b/agent/models.py
index a255e63..fc838ed 100644
--- a/agent/models.py
+++ b/agent/models.py
@@ -36,6 +36,7 @@ class HypResult:
     tle_confirmed: int = 0
     analysis_error: str = ""
     invalid_why: str = ""
+    invalid_sample: str = ""                       # начало первого недопустимого теста: ремонт видит, что не так
     bad_why: str = ""
     needs_repair: bool = False
     repair_reason: str = ""
diff --git a/agent/prompts/__init__.py b/agent/prompts/__init__.py
index b5b7778..92134c9 100644
--- a/agent/prompts/__init__.py
+++ b/agent/prompts/__init__.py
@@ -19,6 +19,7 @@ REASONING_NONE = load("reasoning_none")
 WRITER = load("writer")
 HYPOTHESIS_CRITIC = load("critic")
 GENERATOR_REPAIR = load("generator_repair")
+CHECKER_REPAIR = load("checker_repair")
 ONESHOT = load("oneshot")

 GENERATOR_ADVICE = {key: load(f"advice/{key}") for key in ("tle", "logic", "hash", "re")}
diff --git a/agent/prompts/advice/logic.md b/agent/prompts/advice/logic.md
index 6e19e02..3b19d82 100644
--- a/agent/prompts/advice/logic.md
+++ b/agent/prompts/advice/logic.md
@@ -1 +1 @@
-Если construction не задаёт прямую форму, допускается короткий ограниченный по времени поиск по seed; он не должен содержать готовый контртест.
\ No newline at end of file
+Если construction не задаёт точную форму, генерируй случайные маленькие входы из семейства trigger: система сама прогонит сотни seed.
diff --git a/agent/prompts/analyst.md b/agent/prompts/analyst.md
index 98e6560..11cdf0b 100644
--- a/agent/prompts/analyst.md
+++ b/agent/prompts/analyst.md
@@ -28,16 +28,23 @@ construction: <инварианты допустимого семейства в
 cost: <для TLE: подстановка предельных параметров, числа операций и работы эталона на construction; иначе «неприменимо»>

 Классы: edge — край; tle — сложность; overflow — переполнение; precision — округление; hash — настоящая
-коллизия; logic — неверная логика; re — падение. Каждое поле короткое, но construction обязательна: это не
-готовый тест, а правило построения допустимых данных. Не пиши тавтологии вроде «подобрать контрпример».
-Construction обязана соблюдать все ограничения условия: диапазоны, различность, связность, формат. Ошибка,
-которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
+коллизия; logic — неверная логика; re — падение. Каждое поле — 1–3 коротких предложения без выкладок и пересчётов
+(ответ обрезается по длине, и неполная гипотеза пропадает). construction обязательна: это правило построения
+допустимых данных или маленький конкретный вход. Не пиши тавтологии вроде «подобрать контрпример».
+
+Где искать, по порядку: сравни неправильное решение с эталоном построчно. Частые места ошибок: константы и
+границы (размер массива, границы бинпоиска, INF, начальный ответ, лимит окна или перебора) меньше, чем допускают
+ограничения; строгое и нестрогое сравнение; порядок обработки равных значений и событий; ответ берётся первый
+найденный вместо лучшего; не сброшено состояние между наборами; переполнение int; рекурсия глубины N; сложность
+на худшем допустимом входе. Две гипотезы делай про РАЗНЫЕ места кода.
+Construction обязана соблюдать все ограничения условия: диапазоны, целочисленность, различность, связность,
+формат. Ошибка, которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
 оцени минимальный размер строками/записями и не предлагай несовместимое произведение количества на длину.

 Сначала проверь код, выполняющийся до чтения входа, и дорогую предобработку, которую эталон может избежать
 ранним выходом: это сильная TLE-гипотеза. Если эталон умеет ранний выход, сначала рассмотри МИНИМАЛЬНЫЙ
 допустимый вход, который включает этот выход; не раздувай число запросов и длины без необходимости. Для TLE
-cost обязан подставлять предельные параметры, размер входа, число операций и объяснять, почему эталон быстрее.
+cost — одна-две строки: предельные параметры, число операций у неправильного решения и у эталона.
 Не называй hash-гипотезой простое попадание в корзину: если
 после хэширования код сравнивает полные значения (`==`, `in` со списком исходных значений), коллизия сама по себе
 не даёт WA. Код генератора не пиши; примеры из условия не используй.
diff --git a/agent/prompts/checker_repair.md b/agent/prompts/checker_repair.md
new file mode 100644
index 0000000..65420bb
--- /dev/null
+++ b/agent/prompts/checker_repair.md
@@ -0,0 +1,21 @@
+Ты чинишь checker олимпиадной задачи с неединственным ответом.
+
+## Условие
+{statement}
+
+## Текущий checker.py
+```python
+{checker}
+```
+
+Этот checker ОТВЕРГ ответ правильного (эталонного) решения на тестах ниже. Эталон заведомо прав, значит checker
+проверяет лишнее или проверяет неверно.
+
+{cases}
+
+Найди ошибочную проверку и исправь её. Требования:
+- `def check(inp: str, out: str, ref: str) -> bool`: inp — тест, out — проверяемый вывод, ref — вывод эталона на этом тесте.
+- True, только если out — правильный ответ по условию. Оптимизируемую величину (число, длину, стоимость) сравни с той же величиной в ref; если ответа нет по ref, out тоже должен сказать, что ответа нет.
+- Затем проверь допустимость самого ответа ровно по тексту условия и самым простым способом. Не добавляй проверок «по смыслу», которые условие не требует или которые следуют из других проверок.
+- Ничего не печатай; неверный формат out — False.
+Выведи строку `### checker.py` и под ней один блок ```python с полным кодом, без пояснений.
diff --git a/agent/prompts/generator_repair.md b/agent/prompts/generator_repair.md
index 2db989a..81ee81b 100644
--- a/agent/prompts/generator_repair.md
+++ b/agent/prompts/generator_repair.md
@@ -1,4 +1,4 @@
-Предыдущий генератор не был исполняемым. Не анализируй заново задачу и не объясняй ошибку:
+Предыдущий генератор не дал проверяемого результата. Не анализируй задачу заново и не объясняй ошибку:
 сразу выведи новый полный Python 3 генератор для уже данной гипотезы.

 ## Входной формат задачи
@@ -12,11 +12,11 @@

 ## Телеметрия исполнения
 {feedback}
-
-Верни только исходный код, без Markdown, комментариев и объяснений; не более 70 строк. Прочитай seed из
-`sys.argv[1]`, не читай stdin и гарантированно напечатай один допустимый тест. Сохрани mechanism; construction
-меняй, только если валидатор отклонил вход из-за неё самой, и тогда минимально. Не копируй старый незаконченный
-текст и не используй готовый ручной вход. Для TLE прямо конструируй худший допустимый случай,
-а не запускай и не моделируй решения. Телеметрия валидатора — факт: исправь указанное нарушение формата, а не
-повторяй его. При лимите входа в байтах сначала собери `data`, сделай `assert len(data.encode()) <= лимит`, и
-только затем выведи его одним вызовом.
\ No newline at end of file
+{validator}
+Верни только исходный код, не более 70 строк, без комментариев и объяснений; не подбирай пример вручную. Прочитай
+seed из `sys.argv[1]`, не читай stdin и гарантированно напечатай один допустимый тест. Сохрани mechanism;
+construction меняй, только если валидатор отклонил вход из-за неё самой, и тогда минимально. Телеметрия валидатора —
+факт: исправь указанное нарушение (диапазон, целочисленность, различность, формат строк), а не повторяй его. Если
+точного правила нет, генерируй случайные маленькие входы из семейства trigger, каждый seed — новый вход. Для TLE
+прямо конструируй худший допустимый случай, а не моделируй решения. При лимите входа в байтах сначала собери
+`data`, сделай `assert len(data.encode()) <= лимит`, и только затем выведи его одним вызовом.
diff --git a/agent/prompts/memory.md b/agent/prompts/memory.md
index cfa2e74..1e4cfe1 100644
--- a/agent/prompts/memory.md
+++ b/agent/prompts/memory.md
@@ -9,4 +9,7 @@
 - НЕДОПУСТИМА: вход нарушает условие (валидатор, лимит размера или правильное решение не справилось). Не
   повторяй эту конструкцию; если ошибка проявляется только на недопустимом входе, отбрось и саму причину.
 - НЕДОСТОВЕРНО: checker ошибается, WA здесь не доказательство; ищи RE/TLE или другой класс.
+Если две гипотезы одного класса уже ОПРОВЕРГНУТЫ, смени класс или место кода. Если точные конструкции не
+сработали, дай гипотезу-поиск: семейство маленьких входов (размеры 1..8), на котором решения могут разойтись,
+с trigger и construction в виде правил случайной генерации.
 Сначала кратко (до 5 строк) разложи историю по статусам, затем выдай новые гипотезы.
\ No newline at end of file
diff --git a/agent/prompts/spec.md b/agent/prompts/spec.md
index ca24f39..0bb690c 100644
--- a/agent/prompts/spec.md
+++ b/agent/prompts/spec.md
@@ -15,12 +15,14 @@
 - У каждой проверки оставь короткий комментарий с фразой из условия, на которой она основана; других длинных комментариев не пиши.
 - Нарушение: sys.exit("короткая причина"). Всё верно: обычное завершение (код 0).
 - Лишние пробелы в конце строк и перевод строки в конце файла допустимы.
-- Ограничение на размер всего входа («размер входа не превышает 1 Мб») тоже проверяй: len(data.encode()).
+- Размер всего входа в байтах проверяй ТОЛЬКО если в условии прямо написан такой лимит. Если его нет, размер не ограничивай: максимальный тест (N = 10^5–10^6) занимает мегабайты и обязан проходить.
 - Валидатор должен успевать за 1–2 секунды на максимальном входе: проверку гарантий перебором пар (непересечение, различность сложных объектов) делай за O(N log N) или только при N ≤ 2000.

 3. Напиши генератор случайных МАЛЕНЬКИХ тестов. Оформи: строка `### gen.py`, под ней блок ```python с кодом.
 - Запуск: python gen.py <seed>; сделай random.seed(int(sys.argv[1])) и напечатай ОДИН тест.
-- Тесты маленькие (их будут тысячами сравнивать с правильным решением), но разнообразные: размеры от минимальных, граничные значения из ограничений, повторы и равные элементы, особые случаи из текста условия. Выбирай случай по seed.
+- Тесты маленькие (их будут тысячами сравнивать с правильным решением): в большинстве seed размеры 1..8 (N, число строк, длины), иногда до 30; тест не длиннее ~1000 байт. Значения разнообразные: малые числа (частые равенства и соседние значения), граничные значения из ограничений (0, 1, максимум, минимум), особые случаи из текста условия. Выбирай случай по seed.
+- Если почти любой случайный вход даёт тривиальный ответ («NO», -1, 0, пустой), то примерно в половине seed строй вход с нетривиальным ответом явно (например, сначала собери допустимую структуру, потом добавь случайные лишние элементы).
+- Сложные гарантии (непересечение, дерево, связность, различность) обеспечивай построением, а не случайным выбором с надеждой на удачу.
 - Обязательно генерируй и входы, для которых условие предписывает особый ответ (противоречивые данные, ответа нет, ответ неоднозначен), если они допустимы.
 - Не выбирай тест из фиксированного списка: каждый параметр генерируй случайно в своём диапазоне (иногда ставь его на границу), чтобы разные seed давали разные тесты.
 - Каждый тест обязан проходить твой валидатор.
@@ -32,4 +34,5 @@ inp: тест; out: проверяемый вывод; ref: вывод прав
 - Если ответ описывает действия или путь, проигрывай их строго по одному в том порядке, как они записаны, и применяй каждое действие в тот момент, когда оно происходит по условию (не откладывай до конца блока).
 - Если условие требует оптимальный ответ, сравни величину, которую надо оптимизировать (длину, стоимость, число шагов), с той же величиной в ref: ref заведомо оптимален.
 - Не запрещай ничего, что не запрещено условием (например, несколько однотипных действий подряд).
+- Проверяй минимальный набор свойств, который требует условие. Не добавляй проверок «по смыслу» (связность, порядок номеров, формат чисел строже условия): лишняя проверка отвергнет правильный ответ. Сначала сравни оптимизируемую величину с ref, потом проверь допустимость самого ответа простейшим способом.
 - Комментарии короткие, без рассуждений в коде.
diff --git a/agent/prompts/writer.md b/agent/prompts/writer.md
index d01c878..ba731e8 100644
--- a/agent/prompts/writer.md
+++ b/agent/prompts/writer.md
@@ -11,12 +11,18 @@

 {advice}

-Верни только исходный код — без Markdown, заголовков, пояснений и комментариев. Не более 70 строк.
-Запуск будет `python generator.py SEED`: прочитай seed из `sys.argv[1]`, не читай stdin и при ЛЮБОМ seed
-безусловно напечатай один полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Не определяй
-`main()` без её вызова. Строй данные из construction, не вставляй заранее подобранный готовый вход. Для TLE
-строится прямой максимальный худший случай, без симуляции решений. Сохраняй все инварианты construction; меняй
-случайно только свободные параметры. Если есть байтовый лимит, ОБЯЗАТЕЛЬНО собирай `data`, проверяй
-`assert len(data.encode()) <= лимит` до stdout и не печатай построчно до этой проверки. Границы длины полей
-соблюдай буквально: например, если строки только из `a`–`z` и не длиннее L, не добавляй цифры и не делай
-длину L+суффикс.
\ No newline at end of file
+Верни только исходный код, не более 70 строк. Комментарии запрещены (не больше одной короткой строки): НЕ подбирай
+и не проверяй пример вручную и не рассуждай в коде, ответ на тесте система вычислит сама.
+Запуск: `python generator.py SEED`; seed из `sys.argv[1]`, stdin не читай; при ЛЮБОМ seed безусловно напечатай один
+полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Если определяешь `main()`, вызови её.
+Как строить:
+- construction задаёт точное правило или маленький конкретный вход: построй его, а свободные параметры (значения,
+  размеры, позиции, порядок) меняй от seed.
+- Точного правила нет: напиши СЛУЧАЙНЫЙ генератор маленьких входов из семейства trigger, каждый seed — новый вход
+  (размеры 1..8, малые значения, частые равенства, соседние числа, границы диапазонов). Система прогонит сотни seed
+  и сама сравнит ответ неправильного решения с правильным.
+- TLE: прямой максимальный худший случай, без симуляции решений.
+Каждый тест обязан соблюдать ВСЕ ограничения условия: диапазоны, целочисленность (если числа целые, никаких
+дробей и корней), различность, гарантии (дерево, связность, непересечение) и расположение чисел по строкам как в
+образце. Если есть байтовый лимит, собери `data`, сделай `assert len(data.encode()) <= лимит` и выведи одним
+вызовом. Границы длины полей соблюдай буквально.
diff --git a/agent/run.py b/agent/run.py
index bf1c578..6613da3 100644
--- a/agent/run.py
+++ b/agent/run.py
@@ -39,6 +39,9 @@ class Agent:
                           save=not a.no_save, force_save=a.retry_found, cross=not a.no_cross,
                           critic=a.critic, repair=not a.no_repair, repair_limit=a.repair_limit,
                           mutate=not a.no_mutate)
+        self.t0 = time.time()
+        if a.deadline:
+            self.cfg.hard_stop = self.t0 + (a.deadline + config.ROUND_GRACE_MIN) * 60
         self.submission = manifest.CandidateManifest(a.problems)
         self.rundir = config.RUNS_DIR / f"agent-{time.strftime('%Y%m%d-%H%M%S')}"
         self.rundir.mkdir(parents=True)
@@ -55,6 +58,8 @@ class Agent:
         self.status: dict[tuple[str, str], str] = {}
         self.stats: dict[str, list[int]] = {}  # класс гипотезы -> [проверено, взломало цель]
         self.checker_errors: dict[str, int] = {}  # задача -> сколько раз checker отверг вывод эталона
+        self.checker_repairs: dict[str, int] = {}  # задача -> попыток ремонта checker'а в этом запуске
+        self.checker_fixed: set[str] = set()
         self.submitter = (Submitter(config.submit_command(), a.problems, self.rundir, self.log, tasks=a.tasks)
                           if a.submit else None)
         self.memory_dir = config.memory_dir(a.problems)
@@ -119,11 +124,71 @@ class Agent:
                 j, broken, self.rundir / f"{n}-stress", tests=a.stress_tests, time_budget=a.stress_time,
                 workers=a.workers, save=not a.no_save, trust_wa=self.trust_wa[n],
                 force_save=self.overwrite_found[n], targets=targets, first_seed=first, log=self.log))
+        self.maybe_fix_checker(n)
         if not a.no_mutate:
             self.free_phase(n, "mutate", lambda first: mutate(
                 j, broken, self.rundir / f"{n}-mutate", tests=config.MUTATE_TESTS, time_budget=a.mutate_time,
                 workers=a.workers, save=not a.no_save, trust_wa=self.trust_wa[n],
                 force_save=self.overwrite_found[n], targets=targets, first_seed=first, log=self.log))
+        self.maybe_fix_checker(n)
+
+    def maybe_fix_checker(self, n: str) -> None:
+        """Checker отверг вывод эталона: просим модель его починить, затем перепроверяем отложенные WA."""
+        j = self.judges.get(n)
+        if (not j or not j.check or not j.checker_failures or self.stop.is_set() or self.late() or not self.a.rounds
+                or self.checker_repairs.get(n, 0) >= config.CHECKER_MAX_REPAIRS):
+            return
+        if not self.token_budget.reserve(config.CHECKER_REPAIR_RESERVE):
+            return
+        self.checker_repairs[n] = self.checker_repairs.get(n, 0) + 1
+        try:
+            code, used = spec.repair_checker(j.task, list(j.checker_failures), log=self.log)
+        except llm.QuotaError as e:
+            self.token_budget.settle(config.CHECKER_REPAIR_RESERVE, 0)
+            self.log(f"[{n}] квота исчерпана на ремонте checker'а: {e}")
+            self.stop.set()
+            return
+        except Exception as e:  # noqa: BLE001
+            self.token_budget.settle(config.CHECKER_REPAIR_RESERVE, 0)
+            self.log(f"[{n}] ремонт checker'а упал: {type(e).__name__}: {e}")
+            return
+        self.token_budget.settle(config.CHECKER_REPAIR_RESERVE, used)
+        self.tokens[n] = self.tokens.get(n, 0) + used
+        self.log.event(kind="checker_repair", task=n, ok=bool(code), tokens=used, cases=len(j.checker_failures))
+        if not code:
+            self.log(f"[{n}] checker починить не вышло: WA этой задачи по-прежнему не засчитываются")
+            return
+        j.reload_checker()
+        self.trust_wa[n] = True
+        self.checker_fixed.add(n)
+        self.log(f"[{n}] checker исправлен (версия {j.checker_rev}): WA снова засчитываются, перепроверяю отложенные")
+        self.rejudge_suspects(n)
+
+    def rejudge_suspects(self, n: str) -> None:
+        """Тесты с WA, которые не засчитали из-за сбоившего checker'а, перепроверяем новым checker'ом."""
+        j, before = self.judges[n], set(self.broken[n])
+        how: dict[str, str] = {}
+        for f in sorted(self.rundir.glob(f"{n}-*/hack-{n}-*.in.suspect")):
+            k = f.name[len(f"hack-{n}-"):-len(".in.suspect")]
+            if k not in j.wrong or k in self.broken[n] or not self.wanted(n, k):
+                continue
+            inp = f.read_bytes().decode()
+            v = j.judge(inp, [k])[k]
+            if not v.hack:
+                continue
+            self.broken[n].add(k)
+            how[k] = v.verdict
+            saved = j.save(k, inp, force=k in self.overwrite_found.get(n, set())) if not self.a.no_save else None
+            hacked = {k: {"verdict": v.verdict, "why": v.why[:200], "saved": str(saved) if saved else None,
+                          "valid": v.valid}}
+            self.submission.record_hacks(n, hacked)
+            self.log(f"[{n}] отложенный тест {f.parent.name}/{f.name}: HACK {n}-{k} {v.verdict}")
+        if how:
+            self.mark(n, before, None, how)
+
+    def late(self) -> bool:
+        """Время запуска на исходе: новые LLM-раунды не начинаем (лимит закрытого теста 30 минут на все задачи)."""
+        return bool(self.a.deadline) and time.time() - self.t0 > self.a.deadline * 60

     def free_phase(self, n: str, kind: str, search) -> None:
         """Учёт бесплатной фазы (стресс, мутации): seed между запусками, checker, лог, манифест, статусы."""
@@ -142,11 +207,16 @@ class Agent:
     # ---------- раунды
     def attack_task(self, n: str, rnd: int) -> None:
         j, a = self.judges[n], self.a
+        self.maybe_fix_checker(n)
         for k in j.wrong:
             if not self.wanted(n, k):
                 continue
             if self.stop.is_set():
                 return
+            if self.late() and k not in self.broken[n]:
+                self.status[(n, k)] = f"{self.status[(n, k)]}⏱" if self.status.get((n, k)) else "время"
+                continue
+            self.maybe_fix_checker(n)
             if k in self.broken[n]:
                 continue
             pair = (n, k)
@@ -163,13 +233,14 @@ class Agent:
                 continue
             if done >= rnd:  # этот раунд уже сделан в прошлом запуске
                 continue
-            if self.tokens[n] >= a.budget:
+            if a.budget and self.tokens[n] >= a.budget:
                 self.status[(n, k)] = "бюджет"
                 continue
             before = set(self.broken[n])
             memory = mem.get("memory", [])
-            if any(item.get("verdicts", {}).get("CHECKER_ERROR", 0) for item in memory):
-                self.trust_wa[n] = False
+            if any(item.get("verdicts", {}).get("CHECKER_ERROR", 0) and item.get("checker_rev", 0) == j.checker_rev
+                   for item in memory):
+                self.trust_wa[n] = False  # этот же checker уже сбоил в прошлых раундах
             if not self.token_budget.reserve(a.round_reserve):
                 self.status[(n, k)] = "общий бюджет"
                 self.log.event(kind="global_budget", task=n, k=k, phase="round")
@@ -224,7 +295,7 @@ class Agent:

     def run(self) -> int:
         a = self.a
-        t0 = time.time()
+        t0 = self.t0
         self.log.event(kind="config", **{k: (str(v) if isinstance(v, Path) else sorted(v) if isinstance(v, set) else v)
                                      for k, v in vars(a).items()})
         tasks = task_dirs(a.problems, a.tasks)
@@ -234,10 +305,16 @@ class Agent:
             for rnd in range(1, a.rounds + 1):
                 if self.stop.is_set():
                     break
+                if self.late():
+                    self.log(f"Прошло {a.deadline:g} мин (--deadline): новые раунды не начинаю")
+                    break
                 list(ex.map(lambda n: self.attack_task(n, rnd), list(self.judges)))
                 self.table(f"после раунда {rnd}")
         self.log(f"Классы гипотез [проверено, взломало цель]: {self.stats}")
         for n, c in sorted(self.checker_errors.items()):
+            if n in self.checker_fixed and not self.judges[n].checker_failures:
+                self.log(f"[{n}] checker отвергал вывод правильного решения ({c} раз) и был исправлен во время прогона")
+                continue
             self.log(f"ВНИМАНИЕ [{n}]: checker {c} раз отверг вывод правильного решения, он ошибается. WA этой задачи "
                      f"проверь вердиктом системы; стоит перегенерировать: --tasks {n} --respec")
         self.log(f"Время {round((time.time() - t0) / 60, 1)} мин. Лог: {self.rundir}/{config.RUN_LOG}. "
@@ -271,14 +348,18 @@ def main(argv=None, *, prog=None) -> int:
     ap.add_argument("--time", type=float, default=config.DEFAULT_TEST_TIME, help="секунд на гипотезу")
     ap.add_argument("--stress-tests", type=int, default=config.DEFAULT_STRESS_TESTS)
     ap.add_argument("--stress-time", type=float, default=config.DEFAULT_STRESS_TIME, help="секунд стресса на задачу")
-    ap.add_argument("--budget", type=int, default=config.DEFAULT_TASK_BUDGET, help="токенов на задачу за запуск")
+    ap.add_argument("--budget", type=int, default=config.DEFAULT_TASK_BUDGET,
+                    help="токенов на задачу за запуск (0 = без лимита на задачу, только общий)")
     ap.add_argument("--total-budget", type=int, default=config.DEFAULT_TOTAL_BUDGET,
-                    help="общий токенный бюджет текущего запуска (0 = без ограничения; по умолчанию 80 000)")
+                    help="общий токенный бюджет текущего запуска (0 = без ограничения; по умолчанию 500 000)")
     ap.add_argument("--round-reserve", type=int, default=config.ROUND_TOKEN_RESERVE,
                     help="консервативный резерв токенов на один LLM-раунд")
     ap.add_argument("--spec-reserve", type=int, default=config.SPEC_TOKEN_RESERVE,
                     help="консервативный резерв токенов на одну некэшированную Spec-фазу")
     ap.add_argument("--parallel", type=int, default=config.DEFAULT_PARALLEL, help="задач одновременно")
+    ap.add_argument("--deadline", type=float, default=config.DEFAULT_DEADLINE_MIN,
+                    help="минут от старта, после которых новые LLM-раунды не начинаются (0 = без ограничения); "
+                         "уже идущие раунды доигрываются, обычно за 1–3 минуты")
     ap.add_argument("-j", "--workers", type=int, default=config.DEFAULT_WORKERS,
                     help="потоков на прогон тестов (0 = ядра / число задач)")
     ap.add_argument("--no-stress", action="store_true")
diff --git a/agent/services/executor.py b/agent/services/executor.py
index f903d1a..e96fe1d 100644
--- a/agent/services/executor.py
+++ b/agent/services/executor.py
@@ -8,7 +8,7 @@ from concurrent.futures import ThreadPoolExecutor
 from pathlib import Path

 from agent.config import (BATCHES_PER_WORKER, DUP_STOP_COUNT, DUP_TEST_RATIO, FIRST_BATCH_SIZE, GEN_TIMEOUT,
-                          INVALID_STOP_TESTS, SINGLE_TEST_DUP_LIMIT, TLE_CONFIRM_RUNS)
+                          INVALID_SAMPLE_CHARS, INVALID_STOP_TESTS, SINGLE_TEST_DUP_LIMIT, TLE_CONFIRM_RUNS)
 from agent.judge import PYTHON, TOOL_ENV, Judge, last_line, run
 from agent.models import Hypothesis, HypResult
 from agent.services.gen_prep import prepare_generator, repair_stdlib_imports
@@ -155,9 +155,19 @@ def execute(j: Judge, code: str, name: str, primary: str | None, broken: set, wo
                             res.sample_ok = inp[:400]
                         if v.verdict == "INVALID" and not res.invalid_why:
                             res.invalid_why = v.why[:200]
+                            res.invalid_sample = inp[:INVALID_SAMPLE_CHARS]
                         if v.verdict == "BAD_TEST" and not res.bad_why:
                             res.bad_why = v.why[:200]
-                    if v.hack and (v.verdict != "WA" or trust_wa):
+                    if v.hack and v.verdict == "WA" and not trust_wa:
+                        # checker задачи уже сбоил: WA не засчитываем, но сохраняем. Когда оркестратор починит
+                        # checker, он перепроверит эти тесты (Agent.rejudge_suspects).
+                        with lock:
+                            if k not in broken and k not in res.suspect:
+                                (workdir / f"hack-{j.n}-{k}.in.suspect").write_bytes(inp.encode())
+                                res.suspect[k] = {"verdict": v.verdict, "seed": s, "why": v.why[:200],
+                                                  "checker_errors": 0}
+                        continue
+                    if v.hack:
                         with lock:
                             if k in broken:
                                 continue
diff --git a/agent/services/spec_check.py b/agent/services/spec_check.py
index a99ada9..e316979 100644
--- a/agent/services/spec_check.py
+++ b/agent/services/spec_check.py
@@ -5,9 +5,14 @@ import importlib.util
 import tempfile
 from pathlib import Path

-from agent.config import SPEC_CHECK_TIMEOUT, SPEC_GEN_MAX_BAD, SPEC_GEN_SEEDS, SPEC_MIN_UNIQUE
+from agent.config import (SPEC_CHECK_TIMEOUT, SPEC_GEN_FIRST_FAIL, SPEC_GEN_MAX_BAD, SPEC_GEN_MAX_MEDIAN_BYTES,
+                          SPEC_GEN_MIN_GOOD, SPEC_GEN_SEEDS, SPEC_MIN_UNIQUE_SHARE, SPEC_PADDED_BYTES)
 from agent.judge import PYTHON, TOOL_ENV, command, last_line, run, same_tokens
-from agent.problem import examples, source, statement
+from agent.problem import examples, input_limit, source, statement
+
+
+# Замечание, а не отказ: судья всё равно убирает выдуманный лимит размера (judge.core.strip_size_checks).
+PADDED_PROBLEM = "Валидатор отклонил пример 1 из условия, к последней строке которого добавлены пробелы"


 def _load_check(code: str):
@@ -22,12 +27,19 @@ def _load_check(code: str):
         Path(f.name).unlink(missing_ok=True)

 def check_gen(task: Path, gcode: str | None, vcode: str | None,
-              ccode: str | None = None) -> tuple[list[str], list[str]]:
-    """(проблемы генератора, проблемы checker'а на тестах генератора)."""
+              ccode: str | None = None) -> tuple[list[str], list[str], list[str]]:
+    """(проблемы генератора, мелкие замечания к генератору, проблемы checker'а на тестах генератора).
+
+    Генератор с проблемой непригоден. С замечаниями (часть seed плохая, тесты крупные) он годен: плохие seed стресс
+    отсеет валидатором, а без генератора задача теряет стресс и мутации целиком (финал: задачи 1, 3, 4 из-за 4+
+    плохих seed из 30). Замечания уходят модели на починку, пока есть попытки.
+    """
     if gcode is None:
-        return ["нет блока ```python gen"], []
+        return ["нет блока ```python gen"], [], []
     gp: list[str] = []
+    soft: list[str] = []
     cp: list[str] = []
+    sizes: list[int] = []
     check = None
     if ccode:
         try:
@@ -45,6 +57,8 @@ def check_gen(task: Path, gcode: str | None, vcode: str | None,
         for seed in range(1, SPEC_GEN_SEEDS + 1):
             if len(bad) > SPEC_GEN_MAX_BAD:
                 break
+            if len(bad) == seed - 1 and seed > SPEC_GEN_FIRST_FAIL:  # первые seed все плохие: дальше то же
+                break
             r = run([PYTHON, g.name, str(seed)], "", SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
             if r.status != "OK" or not r.out.strip():
                 bad.append(f"генератор на seed {seed}: {r.status}, {last_line(r.err) or 'пустой вывод'}")
@@ -62,6 +76,7 @@ def check_gen(task: Path, gcode: str | None, vcode: str | None,
                            f"```\n{r.out[:600]}```")
                 continue
             outs.add(r.out)
+            sizes.append(len(r.out.encode()))
             if check is not None and not cp:
                 try:
                     ok = bool(check(r.out, ref.out, ref.out))
@@ -73,16 +88,26 @@ def check_gen(task: Path, gcode: str | None, vcode: str | None,
                 if not ok:
                     cp.append(f"checker отверг вывод правильного решения на тесте генератора (seed {seed}){ref_err}. "
                               f"Тест:\n```\n{r.out[:600]}```\nВывод правильного решения:\n```\n{ref.out[:600]}```")
-        if len(bad) > SPEC_GEN_MAX_BAD:
-            gp.append(bad[0])
-        if not gp and len(outs) < SPEC_MIN_UNIQUE:
-            gp.append(f"генератор почти не меняется: {len(outs)} разных тестов на {SPEC_GEN_SEEDS} seed. "
+        good = len(sizes)
+        if len(bad) > SPEC_GEN_MAX_BAD or good < SPEC_GEN_MIN_GOOD:
+            gp.append(f"годный тест только в {good} из {good + len(bad)} проверенных seed. Пример: {bad[0]}"
+                      if bad else f"годный тест только в {good} seed")
+        elif bad:
+            soft.append(f"{len(bad)} из {good + len(bad)} seed дают негодный тест. Пример: {bad[0]}")
+        if not gp and len(outs) < SPEC_MIN_UNIQUE_SHARE * good:
+            gp.append(f"генератор почти не меняется: {len(outs)} разных тестов на {good} годных seed. "
                       "Генерируй параметры "
                       f"случайно, а не выбирай тест из фиксированного списка")
+        if not gp and sizes:
+            median = sorted(sizes)[len(sizes) // 2]
+            if median > SPEC_GEN_MAX_MEDIAN_BYTES:
+                soft.append(f"тесты крупные: медиана {median} байт. Стресс сравнивает тысячи тестов, а ошибки чаще "
+                            "видны на маленьких: в большинстве seed делай размеры 1..8 (иногда до 30), "
+                            "значения бери и малые, и граничные")
     finally:
         Path(g.name).unlink(missing_ok=True)
         Path(v.name).unlink(missing_ok=True)
-    return gp, cp
+    return gp, soft, cp

 def selfcheck(task: Path, multi: bool | None, vcode: str | None, ccode: str | None) -> tuple[list[str], list[str]]:
     """(проблемы валидатора, проблемы checker'а)."""
@@ -105,6 +130,19 @@ def selfcheck(task: Path, multi: bool | None, vcode: str | None, ccode: str | No
             r = run([PYTHON, f.name], "", SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
             if r.status == "OK":
                 vp.append("Валидатор принял пустой тест, значит он почти ничего не проверяет")
+            if exs and input_limit(task) is None:
+                # Модель любит ограничивать размер входа 1 МБ, которого в условии нет: тогда любой максимальный
+                # тест (TLE) становится INVALID. Пример с хвостом пробелов в 2 МБ такой лимит сразу выдаёт.
+                inp = exs[0][0]
+                padded = inp.rstrip("\n") + " " * SPEC_PADDED_BYTES + "\n"
+                plain_ok = run([PYTHON, f.name], inp, SPEC_CHECK_TIMEOUT, env=TOOL_ENV).status == "OK"
+                r = run([PYTHON, f.name], padded, SPEC_CHECK_TIMEOUT, env=TOOL_ENV)
+                if plain_ok and r.status != "OK":
+                    why = "таймаут" if r.status == "TLE" else last_line(r.err or r.out) or f"код {r.code}"
+                    vp.append(f"{PADDED_PROBLEM} "
+                              f"(всего ~{SPEC_PADDED_BYTES // 10**6} МБ). Причина: {why}. В условии НЕТ лимита на "
+                              "размер входа, а пробелы в конце строк допустимы: убери проверку размера входа "
+                              "(максимальный тест занимает мегабайты) и не отклоняй хвостовые пробелы")
         finally:
             Path(f.name).unlink(missing_ok=True)

diff --git a/agent/services/static_signals.py b/agent/services/static_signals.py
index 8669b84..47d5a19 100644
--- a/agent/services/static_signals.py
+++ b/agent/services/static_signals.py
@@ -62,6 +62,43 @@ def _cpp_loop_helpers(code: str) -> list[str]:
             found.append(name)
     return found

+_NUMBER = re.compile(r"(?<![\w.'])\d[\d']*(?:\.\d+)?(?:[eE][+-]?\d+)?(?![\w.])")
+
+
+def _strip_comments(code: str, python: bool) -> str:
+    if python:
+        return re.sub(r"#[^\n]*", "", code)
+    return re.sub(r"//[^\n]*|/\*.*?\*/", "", code, flags=re.S)
+
+
+def _constants(code: str, python: bool) -> dict[float, str]:
+    """Числовые литералы кода: значение -> как записано. Без строк include и номеров битов."""
+    code = re.sub(r"#\s*include[^\n]*", "", _strip_comments(code, python))
+    found = {}
+    for m in _NUMBER.finditer(code):
+        text = m.group().replace("'", "")
+        try:
+            value = float(text)
+        except ValueError:
+            continue
+        found.setdefault(value, text)
+    return found
+
+
+def foreign_constants(wrong: str, correct: str, python: bool) -> list[str]:
+    """Константы неправильного решения, которых нет в эталоне: границы бинпоиска, размеры окна, eps, INF.
+
+    На финале так выглядели ошибки 2-2 (right = 2000 при ответе до ~14142), 2-4 (rb = 10001) и 5-4 (окно 7500)."""
+    mine, ref = _constants(wrong, python), _constants(correct, python)
+    out = []
+    for value, text in mine.items():
+        if value in ref:
+            continue
+        if value >= 100 or (0 < value < 1):
+            out.append(text)
+    return out[:6]
+
+
 def static_signals(wrong_src: Path, correct_src: Path) -> str:
     """Возвращает до двух общих наблюдений о программе, не создавая и не подставляя тесты."""
     wrong = wrong_src.read_text(encoding="utf-8")
@@ -114,6 +151,11 @@ def static_signals(wrong_src: Path, correct_src: Path) -> str:
         if helpers:
             signals.append(f"Helper {helpers[0]} содержит цикл и несколько раз вызывается в исходнике. "
                            "Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.")
-    return "\n".join(f"- {item}" for item in signals[:2]) or (
+    foreign = foreign_constants(wrong, correct, wrong_src.suffix == ".py")
+    if foreign:
+        signals.insert(0, f"В неправильном решении есть константы, которых нет в эталоне: {', '.join(foreign)}. "
+                          "Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер "
+                          "массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.")
+    return "\n".join(f"- {item}" for item in signals[:3]) or (
         "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника."
     )
diff --git a/agent/strategies/stress.py b/agent/strategies/stress.py
index 18a91c1..8572b39 100644
--- a/agent/strategies/stress.py
+++ b/agent/strategies/stress.py
@@ -29,8 +29,8 @@ def search_with_generator(j: Judge, code: str, name: str, label: str, broken: se
     hacks = "  ".join(f"HACK {j.n}-{x} {d['verdict']}" for x, d in r.hacked.items())
     log(f"[{j.n}] {label}: {r.tests} тестов за {r.seconds}s ({r.stop})  {hacks or 'без взломов'}")
     if r.suspect:
-        log(f"[{j.n}] checker отверг вывод эталона {r.verdicts.get('CHECKER_ERROR', 0)} раз, WA не сохраняю: "
-            f"{', '.join(f'{j.n}-{x}' for x in r.suspect)} (перегенерируй checker: --tasks {j.n} --respec)")
+        log(f"[{j.n}] checker сбоил (отверг вывод эталона), WA отложены до его ремонта: "
+            f"{', '.join(f'{j.n}-{x}' for x in r.suspect)}")
     return r


diff --git a/agent/strategies/targeted.py b/agent/strategies/targeted.py
index c255766..c76b0c6 100644
--- a/agent/strategies/targeted.py
+++ b/agent/strategies/targeted.py
@@ -50,7 +50,7 @@ def round_(j: Judge, k: str, rnd: int, memory: list[dict], broken: set, workdir:
         rd = asdict(r)
         results.append(rd)
         memory.append({
-            "cls": rd["cls"], "type": rd["type"], "trigger": rd["trigger"],
+            "cls": rd["cls"], "type": rd["type"], "trigger": rd["trigger"], "checker_rev": j.checker_rev,
             "mechanism": h.mechanism, "construction": h.construction, "cost": h.cost,
             **{key: rd[key] for key in ("tests", "dups", "verdicts", "gen_errors", "gen_error",
                                         "analysis_error", "sample_ok",
@@ -97,12 +97,14 @@ def round_(j: Judge, k: str, rnd: int, memory: list[dict], broken: set, workdir:
         report(h, m, " mutate")

     for h in hyps:
+        if cfg.hard_stop and time.time() > cfg.hard_stop:
+            log(f"{base}  гипотеза {h.idx}: пропускаю, время запуска на исходе")
+            break
         repaired_first = False
         if not cfg.oneshot:
             if not complete_hypothesis(h):
                 r = HypResult(h.idx, h.cls, h.type, h.trigger,
-                              analysis_error="не заполнены trigger/mechanism/construction"
-                                             + ("/cost" if h.type == "TLE" else ""),
+                              analysis_error="ответ аналитика обрезан: нет trigger или construction",
                               stop="неполная гипотеза")
                 remember(h, r)
                 report(h, r)
@@ -138,7 +140,8 @@ def round_(j: Judge, k: str, rnd: int, memory: list[dict], broken: set, workdir:
         search_around(h, r, f"r{rnd}-h{h.idx}")
         if k in broken:
             break
-        if cfg.repair and repairs_used < cfg.repair_limit and r.needs_repair:
+        if (cfg.repair and repairs_used < cfg.repair_limit and r.needs_repair
+                and not (cfg.hard_stop and time.time() > cfg.hard_stop)):
             repaired = repair(h, r)
             if repaired:
                 h.code = repaired
diff --git a/tests/golden/help.json b/tests/golden/help.json
index 236858d..4482fe3 100644
--- a/tests/golden/help.json
+++ b/tests/golden/help.json
@@ -17,7 +17,7 @@
   "run": {
     "returncode": 0,
     "stderr": "",
-    "stdout": "usage: PROGRAM [-h] [--problems PROBLEMS] [--tasks TASKS [TASKS ...]]\n              [--pairs N-K [N-K ...]] [--retry-found] [--fresh-memory]\n              [--rounds ROUNDS] [--hyp HYP] [--tests TESTS] [--time TIME]\n              [--stress-tests STRESS_TESTS] [--stress-time STRESS_TIME]\n              [--budget BUDGET] [--total-budget TOTAL_BUDGET]\n              [--round-reserve ROUND_RESERVE] [--spec-reserve SPEC_RESERVE]\n              [--parallel PARALLEL] [-j WORKERS] [--no-stress] [--no-mutate]\n              [--mutate-time MUTATE_TIME] [--no-cot] [--no-experts] [--critic]\n              [--no-repair] [--repair-limit REPAIR_LIMIT] [--oneshot]\n              [--respec] [--no-cross] [--no-save] [--submit]\n\nАгент для поиска контртестов\n\noptions:\n  -h, --help            show this help message and exit\n  --problems PROBLEMS\n  --tasks TASKS [TASKS ...]\n                        номера задач (по умолчанию все)\n  --pairs N-K [N-K ...]\n                        атаковать только пары вида 1-5 3-2; без --tasks задачи\n                        выводятся из пар\n  --retry-found         повторно атаковать и accepted-тесты; rejected/unknown\n                        всегда считаются нерешёнными\n  --fresh-memory        начать LLM-рассуждение по выбранным парам заново, не\n                        удаляя старые логи\n  --rounds ROUNDS       раундов на пару (суммарно по всем запускам)\n  --hyp HYP             гипотез за раунд (для экономного прогона: 1)\n  --tests TESTS         seed на гипотезу\n  --time TIME           секунд на гипотезу\n  --stress-tests STRESS_TESTS\n  --stress-time STRESS_TIME\n                        секунд стресса на задачу\n  --budget BUDGET       токенов на задачу за запуск\n  --total-budget TOTAL_BUDGET\n                        общий токенный бюджет текущего запуска (0 = без\n                        ограничения; по умолчанию 80 000)\n  --round-reserve ROUND_RESERVE\n                        консервативный резерв токенов на один LLM-раунд\n  --spec-reserve SPEC_RESERVE\n                        консервативный резерв токенов на одну некэшированную\n                        Spec-фазу\n  --parallel PARALLEL   задач одновременно\n  -j WORKERS, --workers WORKERS\n                        потоков на прогон тестов (0 = ядра / число задач)\n  --no-stress\n  --no-mutate           без мутаций тестов: ни после стресса, ни вокруг\n                        генераторов гипотез\n  --mutate-time MUTATE_TIME\n                        секунд мутаций на задачу после стресса\n  --no-cot\n  --no-experts\n  --critic              добавить проверку гипотез отдельным LLM-запросом\n                        (дороже)\n  --no-repair           не чинить генераторы по ошибке или слабому TLE\n  --repair-limit REPAIR_LIMIT\n                        максимум LLM-ремонтов генератора в одном раунде (по\n                        умолчанию 1)\n  --oneshot             Аналитик и Writer одним запросом\n  --respec              перегенерировать validator/gen/checker\n  --no-cross            не проверять тесты на других решениях задачи\n  --no-save             не писать в found/\n  --submit              отправлять новые тесты после фазы 0 и каждого раунда\n                        командой из SUBMIT_CMD\n"
+    "stdout": "usage: PROGRAM [-h] [--problems PROBLEMS] [--tasks TASKS [TASKS ...]]\n              [--pairs N-K [N-K ...]] [--retry-found] [--fresh-memory]\n              [--rounds ROUNDS] [--hyp HYP] [--tests TESTS] [--time TIME]\n              [--stress-tests STRESS_TESTS] [--stress-time STRESS_TIME]\n              [--budget BUDGET] [--total-budget TOTAL_BUDGET]\n              [--round-reserve ROUND_RESERVE] [--spec-reserve SPEC_RESERVE]\n              [--parallel PARALLEL] [--deadline DEADLINE] [-j WORKERS]\n              [--no-stress] [--no-mutate] [--mutate-time MUTATE_TIME]\n              [--no-cot] [--no-experts] [--critic] [--no-repair]\n              [--repair-limit REPAIR_LIMIT] [--oneshot] [--respec]\n              [--no-cross] [--no-save] [--submit]\n\nАгент для поиска контртестов\n\noptions:\n  -h, --help            show this help message and exit\n  --problems PROBLEMS\n  --tasks TASKS [TASKS ...]\n                        номера задач (по умолчанию все)\n  --pairs N-K [N-K ...]\n                        атаковать только пары вида 1-5 3-2; без --tasks задачи\n                        выводятся из пар\n  --retry-found         повторно атаковать и accepted-тесты; rejected/unknown\n                        всегда считаются нерешёнными\n  --fresh-memory        начать LLM-рассуждение по выбранным парам заново, не\n                        удаляя старые логи\n  --rounds ROUNDS       раундов на пару (суммарно по всем запускам)\n  --hyp HYP             гипотез за раунд (для экономного прогона: 1)\n  --tests TESTS         seed на гипотезу\n  --time TIME           секунд на гипотезу\n  --stress-tests STRESS_TESTS\n  --stress-time STRESS_TIME\n                        секунд стресса на задачу\n  --budget BUDGET       токенов на задачу за запуск (0 = без лимита на задачу,\n                        только общий)\n  --total-budget TOTAL_BUDGET\n                        общий токенный бюджет текущего запуска (0 = без\n                        ограничения; по умолчанию 500 000)\n  --round-reserve ROUND_RESERVE\n                        консервативный резерв токенов на один LLM-раунд\n  --spec-reserve SPEC_RESERVE\n                        консервативный резерв токенов на одну некэшированную\n                        Spec-фазу\n  --parallel PARALLEL   задач одновременно\n  --deadline DEADLINE   минут от старта, после которых новые LLM-раунды не\n                        начинаются (0 = без ограничения); уже идущие раунды\n                        доигрываются, обычно за 1–3 минуты\n  -j WORKERS, --workers WORKERS\n                        потоков на прогон тестов (0 = ядра / число задач)\n  --no-stress\n  --no-mutate           без мутаций тестов: ни после стресса, ни вокруг\n                        генераторов гипотез\n  --mutate-time MUTATE_TIME\n                        секунд мутаций на задачу после стресса\n  --no-cot\n  --no-experts\n  --critic              добавить проверку гипотез отдельным LLM-запросом\n                        (дороже)\n  --no-repair           не чинить генераторы по ошибке или слабому TLE\n  --repair-limit REPAIR_LIMIT\n                        максимум LLM-ремонтов генератора в одном раунде (по\n                        умолчанию 1)\n  --oneshot             Аналитик и Writer одним запросом\n  --respec              перегенерировать validator/gen/checker\n  --no-cross            не проверять тесты на других решениях задачи\n  --no-save             не писать в found/\n  --submit              отправлять новые тесты после фазы 0 и каждого раунда\n                        командой из SUBMIT_CMD\n"
   },
   "verdicts": {
     "returncode": 1,
diff --git a/tests/golden/raw/prompts/ANALYST.md b/tests/golden/raw/prompts/ANALYST.md
index 98e6560..11cdf0b 100644
--- a/tests/golden/raw/prompts/ANALYST.md
+++ b/tests/golden/raw/prompts/ANALYST.md
@@ -28,16 +28,23 @@ construction: <инварианты допустимого семейства в
 cost: <для TLE: подстановка предельных параметров, числа операций и работы эталона на construction; иначе «неприменимо»>

 Классы: edge — край; tle — сложность; overflow — переполнение; precision — округление; hash — настоящая
-коллизия; logic — неверная логика; re — падение. Каждое поле короткое, но construction обязательна: это не
-готовый тест, а правило построения допустимых данных. Не пиши тавтологии вроде «подобрать контрпример».
-Construction обязана соблюдать все ограничения условия: диапазоны, различность, связность, формат. Ошибка,
-которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
+коллизия; logic — неверная логика; re — падение. Каждое поле — 1–3 коротких предложения без выкладок и пересчётов
+(ответ обрезается по длине, и неполная гипотеза пропадает). construction обязательна: это правило построения
+допустимых данных или маленький конкретный вход. Не пиши тавтологии вроде «подобрать контрпример».
+
+Где искать, по порядку: сравни неправильное решение с эталоном построчно. Частые места ошибок: константы и
+границы (размер массива, границы бинпоиска, INF, начальный ответ, лимит окна или перебора) меньше, чем допускают
+ограничения; строгое и нестрогое сравнение; порядок обработки равных значений и событий; ответ берётся первый
+найденный вместо лучшего; не сброшено состояние между наборами; переполнение int; рекурсия глубины N; сложность
+на худшем допустимом входе. Две гипотезы делай про РАЗНЫЕ места кода.
+Construction обязана соблюдать все ограничения условия: диапазоны, целочисленность, различность, связность,
+формат. Ошибка, которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
 оцени минимальный размер строками/записями и не предлагай несовместимое произведение количества на длину.

 Сначала проверь код, выполняющийся до чтения входа, и дорогую предобработку, которую эталон может избежать
 ранним выходом: это сильная TLE-гипотеза. Если эталон умеет ранний выход, сначала рассмотри МИНИМАЛЬНЫЙ
 допустимый вход, который включает этот выход; не раздувай число запросов и длины без необходимости. Для TLE
-cost обязан подставлять предельные параметры, размер входа, число операций и объяснять, почему эталон быстрее.
+cost — одна-две строки: предельные параметры, число операций у неправильного решения и у эталона.
 Не называй hash-гипотезой простое попадание в корзину: если
 после хэширования код сравнивает полные значения (`==`, `in` со списком исходных значений), коллизия сама по себе
 не даёт WA. Код генератора не пиши; примеры из условия не используй.
diff --git a/tests/golden/raw/prompts/CHECKER_REPAIR.md b/tests/golden/raw/prompts/CHECKER_REPAIR.md
new file mode 100644
index 0000000..65420bb
--- /dev/null
+++ b/tests/golden/raw/prompts/CHECKER_REPAIR.md
@@ -0,0 +1,21 @@
+Ты чинишь checker олимпиадной задачи с неединственным ответом.
+
+## Условие
+{statement}
+
+## Текущий checker.py
+```python
+{checker}
+```
+
+Этот checker ОТВЕРГ ответ правильного (эталонного) решения на тестах ниже. Эталон заведомо прав, значит checker
+проверяет лишнее или проверяет неверно.
+
+{cases}
+
+Найди ошибочную проверку и исправь её. Требования:
+- `def check(inp: str, out: str, ref: str) -> bool`: inp — тест, out — проверяемый вывод, ref — вывод эталона на этом тесте.
+- True, только если out — правильный ответ по условию. Оптимизируемую величину (число, длину, стоимость) сравни с той же величиной в ref; если ответа нет по ref, out тоже должен сказать, что ответа нет.
+- Затем проверь допустимость самого ответа ровно по тексту условия и самым простым способом. Не добавляй проверок «по смыслу», которые условие не требует или которые следуют из других проверок.
+- Ничего не печатай; неверный формат out — False.
+Выведи строку `### checker.py` и под ней один блок ```python с полным кодом, без пояснений.
diff --git a/tests/golden/raw/prompts/GENERATOR_ADVICE/logic.md b/tests/golden/raw/prompts/GENERATOR_ADVICE/logic.md
index 6e19e02..3b19d82 100644
--- a/tests/golden/raw/prompts/GENERATOR_ADVICE/logic.md
+++ b/tests/golden/raw/prompts/GENERATOR_ADVICE/logic.md
@@ -1 +1 @@
-Если construction не задаёт прямую форму, допускается короткий ограниченный по времени поиск по seed; он не должен содержать готовый контртест.
\ No newline at end of file
+Если construction не задаёт точную форму, генерируй случайные маленькие входы из семейства trigger: система сама прогонит сотни seed.
diff --git a/tests/golden/raw/prompts/GENERATOR_REPAIR.md b/tests/golden/raw/prompts/GENERATOR_REPAIR.md
index 2db989a..81ee81b 100644
--- a/tests/golden/raw/prompts/GENERATOR_REPAIR.md
+++ b/tests/golden/raw/prompts/GENERATOR_REPAIR.md
@@ -1,4 +1,4 @@
-Предыдущий генератор не был исполняемым. Не анализируй заново задачу и не объясняй ошибку:
+Предыдущий генератор не дал проверяемого результата. Не анализируй задачу заново и не объясняй ошибку:
 сразу выведи новый полный Python 3 генератор для уже данной гипотезы.

 ## Входной формат задачи
@@ -12,11 +12,11 @@

 ## Телеметрия исполнения
 {feedback}
-
-Верни только исходный код, без Markdown, комментариев и объяснений; не более 70 строк. Прочитай seed из
-`sys.argv[1]`, не читай stdin и гарантированно напечатай один допустимый тест. Сохрани mechanism; construction
-меняй, только если валидатор отклонил вход из-за неё самой, и тогда минимально. Не копируй старый незаконченный
-текст и не используй готовый ручной вход. Для TLE прямо конструируй худший допустимый случай,
-а не запускай и не моделируй решения. Телеметрия валидатора — факт: исправь указанное нарушение формата, а не
-повторяй его. При лимите входа в байтах сначала собери `data`, сделай `assert len(data.encode()) <= лимит`, и
-только затем выведи его одним вызовом.
\ No newline at end of file
+{validator}
+Верни только исходный код, не более 70 строк, без комментариев и объяснений; не подбирай пример вручную. Прочитай
+seed из `sys.argv[1]`, не читай stdin и гарантированно напечатай один допустимый тест. Сохрани mechanism;
+construction меняй, только если валидатор отклонил вход из-за неё самой, и тогда минимально. Телеметрия валидатора —
+факт: исправь указанное нарушение (диапазон, целочисленность, различность, формат строк), а не повторяй его. Если
+точного правила нет, генерируй случайные маленькие входы из семейства trigger, каждый seed — новый вход. Для TLE
+прямо конструируй худший допустимый случай, а не моделируй решения. При лимите входа в байтах сначала собери
+`data`, сделай `assert len(data.encode()) <= лимит`, и только затем выведи его одним вызовом.
diff --git a/tests/golden/raw/prompts/MEMORY.md b/tests/golden/raw/prompts/MEMORY.md
index cfa2e74..1e4cfe1 100644
--- a/tests/golden/raw/prompts/MEMORY.md
+++ b/tests/golden/raw/prompts/MEMORY.md
@@ -9,4 +9,7 @@
 - НЕДОПУСТИМА: вход нарушает условие (валидатор, лимит размера или правильное решение не справилось). Не
   повторяй эту конструкцию; если ошибка проявляется только на недопустимом входе, отбрось и саму причину.
 - НЕДОСТОВЕРНО: checker ошибается, WA здесь не доказательство; ищи RE/TLE или другой класс.
+Если две гипотезы одного класса уже ОПРОВЕРГНУТЫ, смени класс или место кода. Если точные конструкции не
+сработали, дай гипотезу-поиск: семейство маленьких входов (размеры 1..8), на котором решения могут разойтись,
+с trigger и construction в виде правил случайной генерации.
 Сначала кратко (до 5 строк) разложи историю по статусам, затем выдай новые гипотезы.
\ No newline at end of file
diff --git a/tests/golden/raw/prompts/SPEC.md b/tests/golden/raw/prompts/SPEC.md
index ca24f39..0bb690c 100644
--- a/tests/golden/raw/prompts/SPEC.md
+++ b/tests/golden/raw/prompts/SPEC.md
@@ -15,12 +15,14 @@
 - У каждой проверки оставь короткий комментарий с фразой из условия, на которой она основана; других длинных комментариев не пиши.
 - Нарушение: sys.exit("короткая причина"). Всё верно: обычное завершение (код 0).
 - Лишние пробелы в конце строк и перевод строки в конце файла допустимы.
-- Ограничение на размер всего входа («размер входа не превышает 1 Мб») тоже проверяй: len(data.encode()).
+- Размер всего входа в байтах проверяй ТОЛЬКО если в условии прямо написан такой лимит. Если его нет, размер не ограничивай: максимальный тест (N = 10^5–10^6) занимает мегабайты и обязан проходить.
 - Валидатор должен успевать за 1–2 секунды на максимальном входе: проверку гарантий перебором пар (непересечение, различность сложных объектов) делай за O(N log N) или только при N ≤ 2000.

 3. Напиши генератор случайных МАЛЕНЬКИХ тестов. Оформи: строка `### gen.py`, под ней блок ```python с кодом.
 - Запуск: python gen.py <seed>; сделай random.seed(int(sys.argv[1])) и напечатай ОДИН тест.
-- Тесты маленькие (их будут тысячами сравнивать с правильным решением), но разнообразные: размеры от минимальных, граничные значения из ограничений, повторы и равные элементы, особые случаи из текста условия. Выбирай случай по seed.
+- Тесты маленькие (их будут тысячами сравнивать с правильным решением): в большинстве seed размеры 1..8 (N, число строк, длины), иногда до 30; тест не длиннее ~1000 байт. Значения разнообразные: малые числа (частые равенства и соседние значения), граничные значения из ограничений (0, 1, максимум, минимум), особые случаи из текста условия. Выбирай случай по seed.
+- Если почти любой случайный вход даёт тривиальный ответ («NO», -1, 0, пустой), то примерно в половине seed строй вход с нетривиальным ответом явно (например, сначала собери допустимую структуру, потом добавь случайные лишние элементы).
+- Сложные гарантии (непересечение, дерево, связность, различность) обеспечивай построением, а не случайным выбором с надеждой на удачу.
 - Обязательно генерируй и входы, для которых условие предписывает особый ответ (противоречивые данные, ответа нет, ответ неоднозначен), если они допустимы.
 - Не выбирай тест из фиксированного списка: каждый параметр генерируй случайно в своём диапазоне (иногда ставь его на границу), чтобы разные seed давали разные тесты.
 - Каждый тест обязан проходить твой валидатор.
@@ -32,4 +34,5 @@ inp: тест; out: проверяемый вывод; ref: вывод прав
 - Если ответ описывает действия или путь, проигрывай их строго по одному в том порядке, как они записаны, и применяй каждое действие в тот момент, когда оно происходит по условию (не откладывай до конца блока).
 - Если условие требует оптимальный ответ, сравни величину, которую надо оптимизировать (длину, стоимость, число шагов), с той же величиной в ref: ref заведомо оптимален.
 - Не запрещай ничего, что не запрещено условием (например, несколько однотипных действий подряд).
+- Проверяй минимальный набор свойств, который требует условие. Не добавляй проверок «по смыслу» (связность, порядок номеров, формат чисел строже условия): лишняя проверка отвергнет правильный ответ. Сначала сравни оптимизируемую величину с ref, потом проверь допустимость самого ответа простейшим способом.
 - Комментарии короткие, без рассуждений в коде.
diff --git a/tests/golden/raw/prompts/WRITER.md b/tests/golden/raw/prompts/WRITER.md
index d01c878..ba731e8 100644
--- a/tests/golden/raw/prompts/WRITER.md
+++ b/tests/golden/raw/prompts/WRITER.md
@@ -11,12 +11,18 @@

 {advice}

-Верни только исходный код — без Markdown, заголовков, пояснений и комментариев. Не более 70 строк.
-Запуск будет `python generator.py SEED`: прочитай seed из `sys.argv[1]`, не читай stdin и при ЛЮБОМ seed
-безусловно напечатай один полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Не определяй
-`main()` без её вызова. Строй данные из construction, не вставляй заранее подобранный готовый вход. Для TLE
-строится прямой максимальный худший случай, без симуляции решений. Сохраняй все инварианты construction; меняй
-случайно только свободные параметры. Если есть байтовый лимит, ОБЯЗАТЕЛЬНО собирай `data`, проверяй
-`assert len(data.encode()) <= лимит` до stdout и не печатай построчно до этой проверки. Границы длины полей
-соблюдай буквально: например, если строки только из `a`–`z` и не длиннее L, не добавляй цифры и не делай
-длину L+суффикс.
\ No newline at end of file
+Верни только исходный код, не более 70 строк. Комментарии запрещены (не больше одной короткой строки): НЕ подбирай
+и не проверяй пример вручную и не рассуждай в коде, ответ на тесте система вычислит сама.
+Запуск: `python generator.py SEED`; seed из `sys.argv[1]`, stdin не читай; при ЛЮБОМ seed безусловно напечатай один
+полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Если определяешь `main()`, вызови её.
+Как строить:
+- construction задаёт точное правило или маленький конкретный вход: построй его, а свободные параметры (значения,
+  размеры, позиции, порядок) меняй от seed.
+- Точного правила нет: напиши СЛУЧАЙНЫЙ генератор маленьких входов из семейства trigger, каждый seed — новый вход
+  (размеры 1..8, малые значения, частые равенства, соседние числа, границы диапазонов). Система прогонит сотни seed
+  и сама сравнит ответ неправильного решения с правильным.
+- TLE: прямой максимальный худший случай, без симуляции решений.
+Каждый тест обязан соблюдать ВСЕ ограничения условия: диапазоны, целочисленность (если числа целые, никаких
+дробей и корней), различность, гарантии (дерево, связность, непересечение) и расположение чисел по строкам как в
+образце. Если есть байтовый лимит, собери `data`, сделай `assert len(data.encode()) <= лимит` и выведи одним
+вызовом. Границы длины полей соблюдай буквально.
diff --git a/tests/golden/rendered/analyst-cot.md b/tests/golden/rendered/analyst-cot.md
index 31bc0d8..83ac7e2 100644
--- a/tests/golden/rendered/analyst-cot.md
+++ b/tests/golden/rendered/analyst-cot.md
@@ -109,6 +109,9 @@ CPU TL: 2 с; память: 256 МиБ; точный лимит размера
 - НЕДОПУСТИМА: вход нарушает условие (валидатор, лимит размера или правильное решение не справилось). Не
   повторяй эту конструкцию; если ошибка проявляется только на недопустимом входе, отбрось и саму причину.
 - НЕДОСТОВЕРНО: checker ошибается, WA здесь не доказательство; ищи RE/TLE или другой класс.
+Если две гипотезы одного класса уже ОПРОВЕРГНУТЫ, смени класс или место кода. Если точные конструкции не
+сработали, дай гипотезу-поиск: семейство маленьких входов (размеры 1..8), на котором решения могут разойтись,
+с trigger и construction в виде правил случайной генерации.
 Сначала кратко (до 5 строк) разложи историю по статусам, затем выдай новые гипотезы.

 Верни до 2 наиболее вероятных гипотез, самые вероятные первыми, строго в формате ниже. Никаких
@@ -123,16 +126,23 @@ construction: <инварианты допустимого семейства в
 cost: <для TLE: подстановка предельных параметров, числа операций и работы эталона на construction; иначе «неприменимо»>

 Классы: edge — край; tle — сложность; overflow — переполнение; precision — округление; hash — настоящая
-коллизия; logic — неверная логика; re — падение. Каждое поле короткое, но construction обязательна: это не
-готовый тест, а правило построения допустимых данных. Не пиши тавтологии вроде «подобрать контрпример».
-Construction обязана соблюдать все ограничения условия: диапазоны, различность, связность, формат. Ошибка,
-которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
+коллизия; logic — неверная логика; re — падение. Каждое поле — 1–3 коротких предложения без выкладок и пересчётов
+(ответ обрезается по длине, и неполная гипотеза пропадает). construction обязательна: это правило построения
+допустимых данных или маленький конкретный вход. Не пиши тавтологии вроде «подобрать контрпример».
+
+Где искать, по порядку: сравни неправильное решение с эталоном построчно. Частые места ошибок: константы и
+границы (размер массива, границы бинпоиска, INF, начальный ответ, лимит окна или перебора) меньше, чем допускают
+ограничения; строгое и нестрогое сравнение; порядок обработки равных значений и событий; ответ берётся первый
+найденный вместо лучшего; не сброшено состояние между наборами; переполнение int; рекурсия глубины N; сложность
+на худшем допустимом входе. Две гипотезы делай про РАЗНЫЕ места кода.
+Construction обязана соблюдать все ограничения условия: диапазоны, целочисленность, различность, связность,
+формат. Ошибка, которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
 оцени минимальный размер строками/записями и не предлагай несовместимое произведение количества на длину.

 Сначала проверь код, выполняющийся до чтения входа, и дорогую предобработку, которую эталон может избежать
 ранним выходом: это сильная TLE-гипотеза. Если эталон умеет ранний выход, сначала рассмотри МИНИМАЛЬНЫЙ
 допустимый вход, который включает этот выход; не раздувай число запросов и длины без необходимости. Для TLE
-cost обязан подставлять предельные параметры, размер входа, число операций и объяснять, почему эталон быстрее.
+cost — одна-две строки: предельные параметры, число операций у неправильного решения и у эталона.
 Не называй hash-гипотезой простое попадание в корзину: если
 после хэширования код сравнивает полные значения (`==`, `in` со списком исходных значений), коллизия сама по себе
 не даёт WA. Код генератора не пиши; примеры из условия не используй.
diff --git a/tests/golden/rendered/analyst-none.md b/tests/golden/rendered/analyst-none.md
index 31bc0d8..83ac7e2 100644
--- a/tests/golden/rendered/analyst-none.md
+++ b/tests/golden/rendered/analyst-none.md
@@ -109,6 +109,9 @@ CPU TL: 2 с; память: 256 МиБ; точный лимит размера
 - НЕДОПУСТИМА: вход нарушает условие (валидатор, лимит размера или правильное решение не справилось). Не
   повторяй эту конструкцию; если ошибка проявляется только на недопустимом входе, отбрось и саму причину.
 - НЕДОСТОВЕРНО: checker ошибается, WA здесь не доказательство; ищи RE/TLE или другой класс.
+Если две гипотезы одного класса уже ОПРОВЕРГНУТЫ, смени класс или место кода. Если точные конструкции не
+сработали, дай гипотезу-поиск: семейство маленьких входов (размеры 1..8), на котором решения могут разойтись,
+с trigger и construction в виде правил случайной генерации.
 Сначала кратко (до 5 строк) разложи историю по статусам, затем выдай новые гипотезы.

 Верни до 2 наиболее вероятных гипотез, самые вероятные первыми, строго в формате ниже. Никаких
@@ -123,16 +126,23 @@ construction: <инварианты допустимого семейства в
 cost: <для TLE: подстановка предельных параметров, числа операций и работы эталона на construction; иначе «неприменимо»>

 Классы: edge — край; tle — сложность; overflow — переполнение; precision — округление; hash — настоящая
-коллизия; logic — неверная логика; re — падение. Каждое поле короткое, но construction обязательна: это не
-готовый тест, а правило построения допустимых данных. Не пиши тавтологии вроде «подобрать контрпример».
-Construction обязана соблюдать все ограничения условия: диапазоны, различность, связность, формат. Ошибка,
-которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
+коллизия; logic — неверная логика; re — падение. Каждое поле — 1–3 коротких предложения без выкладок и пересчётов
+(ответ обрезается по длине, и неполная гипотеза пропадает). construction обязательна: это правило построения
+допустимых данных или маленький конкретный вход. Не пиши тавтологии вроде «подобрать контрпример».
+
+Где искать, по порядку: сравни неправильное решение с эталоном построчно. Частые места ошибок: константы и
+границы (размер массива, границы бинпоиска, INF, начальный ответ, лимит окна или перебора) меньше, чем допускают
+ограничения; строгое и нестрогое сравнение; порядок обработки равных значений и событий; ответ берётся первый
+найденный вместо лучшего; не сброшено состояние между наборами; переполнение int; рекурсия глубины N; сложность
+на худшем допустимом входе. Две гипотезы делай про РАЗНЫЕ места кода.
+Construction обязана соблюдать все ограничения условия: диапазоны, целочисленность, различность, связность,
+формат. Ошибка, которая проявляется только на недопустимом входе, не гипотеза. Если есть лимит входа в байтах, сначала
 оцени минимальный размер строками/записями и не предлагай несовместимое произведение количества на длину.

 Сначала проверь код, выполняющийся до чтения входа, и дорогую предобработку, которую эталон может избежать
 ранним выходом: это сильная TLE-гипотеза. Если эталон умеет ранний выход, сначала рассмотри МИНИМАЛЬНЫЙ
 допустимый вход, который включает этот выход; не раздувай число запросов и длины без необходимости. Для TLE
-cost обязан подставлять предельные параметры, размер входа, число операций и объяснять, почему эталон быстрее.
+cost — одна-две строки: предельные параметры, число операций у неправильного решения и у эталона.
 Не называй hash-гипотезой простое попадание в корзину: если
 после хэширования код сравнивает полные значения (`==`, `in` со списком исходных значений), коллизия сама по себе
 не даёт WA. Код генератора не пиши; примеры из условия не используй.
diff --git a/tests/golden/rendered/memory.md b/tests/golden/rendered/memory.md
index 232436d..015ee46 100644
--- a/tests/golden/rendered/memory.md
+++ b/tests/golden/rendered/memory.md
@@ -9,4 +9,7 @@
 - НЕДОПУСТИМА: вход нарушает условие (валидатор, лимит размера или правильное решение не справилось). Не
   повторяй эту конструкцию; если ошибка проявляется только на недопустимом входе, отбрось и саму причину.
 - НЕДОСТОВЕРНО: checker ошибается, WA здесь не доказательство; ищи RE/TLE или другой класс.
+Если две гипотезы одного класса уже ОПРОВЕРГНУТЫ, смени класс или место кода. Если точные конструкции не
+сработали, дай гипотезу-поиск: семейство маленьких входов (размеры 1..8), на котором решения могут разойтись,
+с trigger и construction в виде правил случайной генерации.
 Сначала кратко (до 5 строк) разложи историю по статусам, затем выдай новые гипотезы.
\ No newline at end of file
diff --git a/tests/golden/rendered/oneshot.md b/tests/golden/rendered/oneshot.md
index 21e9a99..f3e471d 100644
--- a/tests/golden/rendered/oneshot.md
+++ b/tests/golden/rendered/oneshot.md
@@ -106,6 +106,9 @@ CPU TL: 2 с; память: 256 МиБ; точный лимит размера
 - НЕДОПУСТИМА: вход нарушает условие (валидатор, лимит размера или правильное решение не справилось). Не
   повторяй эту конструкцию; если ошибка проявляется только на недопустимом входе, отбрось и саму причину.
 - НЕДОСТОВЕРНО: checker ошибается, WA здесь не доказательство; ищи RE/TLE или другой класс.
+Если две гипотезы одного класса уже ОПРОВЕРГНУТЫ, смени класс или место кода. Если точные конструкции не
+сработали, дай гипотезу-поиск: семейство маленьких входов (размеры 1..8), на котором решения могут разойтись,
+с trigger и construction в виде правил случайной генерации.
 Сначала кратко (до 5 строк) разложи историю по статусам, затем выдай новые гипотезы.


diff --git a/tests/golden/rendered/repair.md b/tests/golden/rendered/repair.md
index 9e7e6f6..87bb07c 100644
--- a/tests/golden/rendered/repair.md
+++ b/tests/golden/rendered/repair.md
@@ -1,4 +1,4 @@
-Предыдущий генератор не был исполняемым. Не анализируй заново задачу и не объясняй ошибку:
+Предыдущий генератор не дал проверяемого результата. Не анализируй задачу заново и не объясняй ошибку:
 сразу выведи новый полный Python 3 генератор для уже данной гипотезы.

 ## Входной формат задачи
@@ -51,10 +51,10 @@ cost: неприменимо
 размер самого медленного входа: 0 байт; максимум среди входов: 0 байт
 подтверждённых TLE-серий: 0; проверочных запусков: 0; validator: принимал

-Верни только исходный код, без Markdown, комментариев и объяснений; не более 70 строк. Прочитай seed из
-`sys.argv[1]`, не читай stdin и гарантированно напечатай один допустимый тест. Сохрани mechanism; construction
-меняй, только если валидатор отклонил вход из-за неё самой, и тогда минимально. Не копируй старый незаконченный
-текст и не используй готовый ручной вход. Для TLE прямо конструируй худший допустимый случай,
-а не запускай и не моделируй решения. Телеметрия валидатора — факт: исправь указанное нарушение формата, а не
-повторяй его. При лимите входа в байтах сначала собери `data`, сделай `assert len(data.encode()) <= лимит`, и
-только затем выведи его одним вызовом.
\ No newline at end of file
+Верни только исходный код, не более 70 строк, без комментариев и объяснений; не подбирай пример вручную. Прочитай
+seed из `sys.argv[1]`, не читай stdin и гарантированно напечатай один допустимый тест. Сохрани mechanism;
+construction меняй, только если валидатор отклонил вход из-за неё самой, и тогда минимально. Телеметрия валидатора —
+факт: исправь указанное нарушение (диапазон, целочисленность, различность, формат строк), а не повторяй его. Если
+точного правила нет, генерируй случайные маленькие входы из семейства trigger, каждый seed — новый вход. Для TLE
+прямо конструируй худший допустимый случай, а не моделируй решения. При лимите входа в байтах сначала собери
+`data`, сделай `assert len(data.encode()) <= лимит`, и только затем выведи его одним вызовом.
diff --git a/tests/golden/rendered/spec.md b/tests/golden/rendered/spec.md
index 91dc627..f30940d 100644
--- a/tests/golden/rendered/spec.md
+++ b/tests/golden/rendered/spec.md
@@ -65,12 +65,14 @@
 - У каждой проверки оставь короткий комментарий с фразой из условия, на которой она основана; других длинных комментариев не пиши.
 - Нарушение: sys.exit("короткая причина"). Всё верно: обычное завершение (код 0).
 - Лишние пробелы в конце строк и перевод строки в конце файла допустимы.
-- Ограничение на размер всего входа («размер входа не превышает 1 Мб») тоже проверяй: len(data.encode()).
+- Размер всего входа в байтах проверяй ТОЛЬКО если в условии прямо написан такой лимит. Если его нет, размер не ограничивай: максимальный тест (N = 10^5–10^6) занимает мегабайты и обязан проходить.
 - Валидатор должен успевать за 1–2 секунды на максимальном входе: проверку гарантий перебором пар (непересечение, различность сложных объектов) делай за O(N log N) или только при N ≤ 2000.

 3. Напиши генератор случайных МАЛЕНЬКИХ тестов. Оформи: строка `### gen.py`, под ней блок ```python с кодом.
 - Запуск: python gen.py <seed>; сделай random.seed(int(sys.argv[1])) и напечатай ОДИН тест.
-- Тесты маленькие (их будут тысячами сравнивать с правильным решением), но разнообразные: размеры от минимальных, граничные значения из ограничений, повторы и равные элементы, особые случаи из текста условия. Выбирай случай по seed.
+- Тесты маленькие (их будут тысячами сравнивать с правильным решением): в большинстве seed размеры 1..8 (N, число строк, длины), иногда до 30; тест не длиннее ~1000 байт. Значения разнообразные: малые числа (частые равенства и соседние значения), граничные значения из ограничений (0, 1, максимум, минимум), особые случаи из текста условия. Выбирай случай по seed.
+- Если почти любой случайный вход даёт тривиальный ответ («NO», -1, 0, пустой), то примерно в половине seed строй вход с нетривиальным ответом явно (например, сначала собери допустимую структуру, потом добавь случайные лишние элементы).
+- Сложные гарантии (непересечение, дерево, связность, различность) обеспечивай построением, а не случайным выбором с надеждой на удачу.
 - Обязательно генерируй и входы, для которых условие предписывает особый ответ (противоречивые данные, ответа нет, ответ неоднозначен), если они допустимы.
 - Не выбирай тест из фиксированного списка: каждый параметр генерируй случайно в своём диапазоне (иногда ставь его на границу), чтобы разные seed давали разные тесты.
 - Каждый тест обязан проходить твой валидатор.
@@ -82,4 +84,5 @@ inp: тест; out: проверяемый вывод; ref: вывод прав
 - Если ответ описывает действия или путь, проигрывай их строго по одному в том порядке, как они записаны, и применяй каждое действие в тот момент, когда оно происходит по условию (не откладывай до конца блока).
 - Если условие требует оптимальный ответ, сравни величину, которую надо оптимизировать (длину, стоимость, число шагов), с той же величиной в ref: ref заведомо оптимален.
 - Не запрещай ничего, что не запрещено условием (например, несколько однотипных действий подряд).
+- Проверяй минимальный набор свойств, который требует условие. Не добавляй проверок «по смыслу» (связность, порядок номеров, формат чисел строже условия): лишняя проверка отвергнет правильный ответ. Сначала сравни оптимизируемую величину с ref, потом проверь допустимость самого ответа простейшим способом.
 - Комментарии короткие, без рассуждений в коде.
diff --git a/tests/golden/rendered/writer-advice.md b/tests/golden/rendered/writer-advice.md
index 2f3b32c..1d335da 100644
--- a/tests/golden/rendered/writer-advice.md
+++ b/tests/golden/rendered/writer-advice.md
@@ -41,14 +41,21 @@ mechanism: неверный переход
 construction: два предмета
 cost: неприменимо

-Если construction не задаёт прямую форму, допускается короткий ограниченный по времени поиск по seed; он не должен содержать готовый контртест.
-
-Верни только исходный код — без Markdown, заголовков, пояснений и комментариев. Не более 70 строк.
-Запуск будет `python generator.py SEED`: прочитай seed из `sys.argv[1]`, не читай stdin и при ЛЮБОМ seed
-безусловно напечатай один полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Не определяй
-`main()` без её вызова. Строй данные из construction, не вставляй заранее подобранный готовый вход. Для TLE
-строится прямой максимальный худший случай, без симуляции решений. Сохраняй все инварианты construction; меняй
-случайно только свободные параметры. Если есть байтовый лимит, ОБЯЗАТЕЛЬНО собирай `data`, проверяй
-`assert len(data.encode()) <= лимит` до stdout и не печатай построчно до этой проверки. Границы длины полей
-соблюдай буквально: например, если строки только из `a`–`z` и не длиннее L, не добавляй цифры и не делай
-длину L+суффикс.
\ No newline at end of file
+Если construction не задаёт точную форму, генерируй случайные маленькие входы из семейства trigger: система сама прогонит сотни seed.
+
+
+Верни только исходный код, не более 70 строк. Комментарии запрещены (не больше одной короткой строки): НЕ подбирай
+и не проверяй пример вручную и не рассуждай в коде, ответ на тесте система вычислит сама.
+Запуск: `python generator.py SEED`; seed из `sys.argv[1]`, stdin не читай; при ЛЮБОМ seed безусловно напечатай один
+полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Если определяешь `main()`, вызови её.
+Как строить:
+- construction задаёт точное правило или маленький конкретный вход: построй его, а свободные параметры (значения,
+  размеры, позиции, порядок) меняй от seed.
+- Точного правила нет: напиши СЛУЧАЙНЫЙ генератор маленьких входов из семейства trigger, каждый seed — новый вход
+  (размеры 1..8, малые значения, частые равенства, соседние числа, границы диапазонов). Система прогонит сотни seed
+  и сама сравнит ответ неправильного решения с правильным.
+- TLE: прямой максимальный худший случай, без симуляции решений.
+Каждый тест обязан соблюдать ВСЕ ограничения условия: диапазоны, целочисленность (если числа целые, никаких
+дробей и корней), различность, гарантии (дерево, связность, непересечение) и расположение чисел по строкам как в
+образце. Если есть байтовый лимит, собери `data`, сделай `assert len(data.encode()) <= лимит` и выведи одним
+вызовом. Границы длины полей соблюдай буквально.
diff --git a/tests/golden/rendered/writer-no-advice.md b/tests/golden/rendered/writer-no-advice.md
index 2e777e2..919d154 100644
--- a/tests/golden/rendered/writer-no-advice.md
+++ b/tests/golden/rendered/writer-no-advice.md
@@ -43,12 +43,18 @@ cost: неприменимо



-Верни только исходный код — без Markdown, заголовков, пояснений и комментариев. Не более 70 строк.
-Запуск будет `python generator.py SEED`: прочитай seed из `sys.argv[1]`, не читай stdin и при ЛЮБОМ seed
-безусловно напечатай один полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Не определяй
-`main()` без её вызова. Строй данные из construction, не вставляй заранее подобранный готовый вход. Для TLE
-строится прямой максимальный худший случай, без симуляции решений. Сохраняй все инварианты construction; меняй
-случайно только свободные параметры. Если есть байтовый лимит, ОБЯЗАТЕЛЬНО собирай `data`, проверяй
-`assert len(data.encode()) <= лимит` до stdout и не печатай построчно до этой проверки. Границы длины полей
-соблюдай буквально: например, если строки только из `a`–`z` и не длиннее L, не добавляй цифры и не делай
-длину L+суффикс.
\ No newline at end of file
+Верни только исходный код, не более 70 строк. Комментарии запрещены (не больше одной короткой строки): НЕ подбирай
+и не проверяй пример вручную и не рассуждай в коде, ответ на тесте система вычислит сама.
+Запуск: `python generator.py SEED`; seed из `sys.argv[1]`, stdin не читай; при ЛЮБОМ seed безусловно напечатай один
+полный допустимый тест через `print(...)` или `sys.stdout.write(data)`. Если определяешь `main()`, вызови её.
+Как строить:
+- construction задаёт точное правило или маленький конкретный вход: построй его, а свободные параметры (значения,
+  размеры, позиции, порядок) меняй от seed.
+- Точного правила нет: напиши СЛУЧАЙНЫЙ генератор маленьких входов из семейства trigger, каждый seed — новый вход
+  (размеры 1..8, малые значения, частые равенства, соседние числа, границы диапазонов). Система прогонит сотни seed
+  и сама сравнит ответ неправильного решения с правильным.
+- TLE: прямой максимальный худший случай, без симуляции решений.
+Каждый тест обязан соблюдать ВСЕ ограничения условия: диапазоны, целочисленность (если числа целые, никаких
+дробей и корней), различность, гарантии (дерево, связность, непересечение) и расположение чисел по строкам как в
+образце. Если есть байтовый лимит, собери `data`, сделай `assert len(data.encode()) <= лимит` и выведи одним
+вызовом. Границы длины полей соблюдай буквально.
diff --git a/tests/golden/smoke.json b/tests/golden/smoke.json
index 0ce93af..63482b6 100644
--- a/tests/golden/smoke.json
+++ b/tests/golden/smoke.json
@@ -6,6 +6,7 @@
         "keys": [
           "budget",
           "critic",
+          "deadline",
           "fresh_memory",
           "hyp",
           "kind",
@@ -88,6 +89,7 @@
         "keys": [
           "budget",
           "critic",
+          "deadline",
           "fresh_memory",
           "hyp",
           "kind",
@@ -157,15 +159,15 @@
   "replay": {
     "calls": [
       {
-        "max_tokens": 2000,
+        "max_tokens": 2600,
         "tag": "analyst 3-2 r1"
       },
       {
-        "max_tokens": 1500,
+        "max_tokens": 2500,
         "tag": "writer 3-2 r1 h1"
       },
       {
-        "max_tokens": 1100,
+        "max_tokens": 2000,
         "tag": "repair 3-2 r1 h1"
       }
     ],
@@ -174,6 +176,7 @@
         "keys": [
           "budget",
           "critic",
+          "deadline",
           "fresh_memory",
           "hyp",
           "kind",
diff --git a/tests/golden/static_signals.json b/tests/golden/static_signals.json
index 34484d2..facf16e 100644
--- a/tests/golden/static_signals.json
+++ b/tests/golden/static_signals.json
@@ -1,52 +1,52 @@
 {
   "1-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "1-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "1-2": "- В неправильном решении есть константы, которых нет в эталоне: 300. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "1-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "1-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "1-4": "- В неправильном решении есть константы, которых нет в эталоне: 10000. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "1-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "10-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "10-1": "- В неправильном решении есть константы, которых нет в эталоне: 0.0000001. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "10-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "10-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "10-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "10-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "10-5": "- В неправильном решении есть константы, которых нет в эталоне: 1e-9. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "2-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "2-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "2-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "2-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "2-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "3-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "3-2": "- Helper slice_max содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
-  "3-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "3-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "3-5": "- Helper calc_hash содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
+  "3-1": "- В неправильном решении есть константы, которых нет в эталоне: 239, 1e9, 99999999. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
+  "3-2": "- В неправильном решении есть константы, которых нет в эталоне: 10e7. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.\n- Helper slice_max содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
+  "3-3": "- В неправильном решении есть константы, которых нет в эталоне: 1000000000, 1000. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
+  "3-4": "- В неправильном решении есть константы, которых нет в эталоне: 7727, 99733. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
+  "3-5": "- В неправильном решении есть константы, которых нет в эталоне: 2e9, 1000000007, 1000000009. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.\n- Helper calc_hash содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
   "4-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "4-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "4-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "4-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "4-4": "- В неправильном решении есть константы, которых нет в эталоне: 100. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "4-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "5-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "5-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "5-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "5-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "5-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "6-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "6-1": "- В неправильном решении есть константы, которых нет в эталоне: 1e18. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "6-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "6-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "6-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "6-4": "- В неправильном решении есть константы, которых нет в эталоне: 100. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "6-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "7-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "7-2": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
   "7-3": "- Helper get_count содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
   "7-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "7-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "7-5": "- В неправильном решении есть константы, которых нет в эталоне: 1000. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "8-1": "- Helper bfs содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
-  "8-2": "- Helper solve содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
-  "8-3": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "8-2": "- В неправильном решении есть константы, которых нет в эталоне: 1e9. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.\n- Helper solve содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
+  "8-3": "- В неправильном решении есть константы, которых нет в эталоне: 100002, 10002. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "8-4": "- Helper bfs содержит цикл и несколько раз вызывается в исходнике. Проверь, не вызывается ли он из вложенных циклов: это потенциальный множитель TLE.",
-  "8-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "8-5": "- В неправильном решении есть константы, которых нет в эталоне: 300000, 1e-10. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "9-1": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
-  "9-2": "- До первого чтения stdin неверное решение безусловно выполняет 1 цикл(а). Это приоритетная TLE-гипотеза даже на малом входе. У эталона после чтения входа есть break: первой проверь минимальный допустимый вход, который вызывает этот ранний выход; не раздувай вход без необходимости.",
-  "9-3": "- До первого чтения stdin неверное решение безусловно выполняет 1 цикл(а). Это приоритетная TLE-гипотеза даже на малом входе. У эталона после чтения входа есть break: первой проверь минимальный допустимый вход, который вызывает этот ранний выход; не раздувай вход без необходимости.\n- Остаток выбирает корзину, но в неё добавляются полные значения, а in сравнивает их на равенство. Одна коллизия остатка не доказывает WA.",
-  "9-4": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника.",
+  "9-2": "- В неправильном решении есть константы, которых нет в эталоне: 100000. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.\n- До первого чтения stdin неверное решение безусловно выполняет 1 цикл(а). Это приоритетная TLE-гипотеза даже на малом входе. У эталона после чтения входа есть break: первой проверь минимальный допустимый вход, который вызывает этот ранний выход; не раздувай вход без необходимости.",
+  "9-3": "- В неправильном решении есть константы, которых нет в эталоне: 100000. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.\n- До первого чтения stdin неверное решение безусловно выполняет 1 цикл(а). Это приоритетная TLE-гипотеза даже на малом входе. У эталона после чтения входа есть break: первой проверь минимальный допустимый вход, который вызывает этот ранний выход; не раздувай вход без необходимости.\n- Остаток выбирает корзину, но в неё добавляются полные значения, а in сравнивает их на равенство. Одна коллизия остатка не доказывает WA.",
+  "9-4": "- В неправильном решении есть константы, которых нет в эталоне: 1000000009, 1000000007, 10000, 100. Проверь, не меньше ли они того, что допускают ограничения (граница бинпоиска, размер массива, окно перебора, INF, eps): если да, построй вход, где ответ или данные за ними.",
   "9-5": "- Надёжных автоматических наблюдений не найдено; проверь семантику исходника."
 }
diff --git a/tests/test_behavior.py b/tests/test_behavior.py
index 2ee02f4..1adb755 100644
--- a/tests/test_behavior.py
+++ b/tests/test_behavior.py
@@ -315,11 +315,60 @@ def test_spec_generator_tolerates_a_few_bad_seeds(cli_repo):
     gen = ("import random, sys\ns = int(sys.argv[1])\nif s in BAD: raise ValueError('empty range in randint(2, 1)')\n"
            "r = random.Random(s); n = r.randint(1, 5)\nprint(n, r.randint(1, 50))\n"
            "print(*[r.randint(1, 20) for _ in range(n)])\nprint(*[r.randint(1, 20) for _ in range(n)])\n")
-    assert check_gen(task, gen.replace("BAD", "{28}"), validator) == ([], [])
-    problems, _ = check_gen(task, gen.replace("BAD", "set(range(1, 31))"), validator)
+    problems, notes, checker = check_gen(task, gen.replace("BAD", "{28}"), validator)
+    assert problems == [] and checker == [] and "seed 28" in notes[0]
+    problems, notes, _ = check_gen(task, gen.replace("BAD", "set(range(3, 31, 3))"), validator)
+    assert problems == [] and notes  # 10 плохих seed из 30: генератор годен, замечание уходит модели
+    problems, _, _ = check_gen(task, gen.replace("BAD", "set(range(1, 31))"), validator)
     assert problems and "seed 1" in problems[0]


+def test_invented_input_size_limit_is_ignored(tmp_path):
+    """Валидатор от модели ограничил вход 1 МБ, которого в условии нет: проверка размера убирается, остальные живы."""
+    from agent.judge.core import strip_size_checks, task_validator, validate_input
+
+    code = ("import sys\ndata = sys.stdin.read()\nencoded = data.encode()\n"
+            "if len(encoded) > 1024 * 1024:\n    sys.exit('input too large')\n"
+            "if len(data) == 0:\n    sys.exit('empty')\n"
+            "n = int(data.split()[0])\nif not 1 <= n <= 10**6:\n    sys.exit('N out of range')\n")
+    stripped = strip_size_checks(code)
+    assert stripped and "1024 * 1024" not in stripped and "'empty'" in stripped
+    task = tmp_path / "1"
+    (task / "artifacts").mkdir(parents=True)
+    (task / "statement.md").write_text("Лимиты: 2 секунды CPU, 256 МиБ памяти.\n\nN до 10^6.\n", encoding="utf-8")
+    (task / "artifacts" / "validator.py").write_text(code, encoding="utf-8")
+    validator = task_validator(task)
+    assert validator.name == "validator.nosize.py"
+    big = "1000000\n" + "1 " * 1_000_000 + "\n"
+    assert validate_input(big, None, validator)[0] is True
+    assert validate_input("0\n", None, validator)[0] is False
+
+
+def test_checker_repair_replaces_broken_checker(cli_repo):
+    """Checker отверг вывод эталона: ремонт принимается, только если новый принимает эталон на этих тестах."""
+    import json as _json
+    from agent.agents import spec
+    from agent.judge import Judge
+
+    task = cli_repo / "problems" / "7"
+    path = artifact_path(task, CHECKER_FILE)
+    good = path.read_text(encoding="utf-8")
+    path.write_text("def check(inp, out, ref):\n    return len(out) > 10**9\n", encoding="utf-8")
+    j = Judge(task)
+    inp = (task / "statement.md").read_text(encoding="utf-8")
+    from agent.problem import examples
+    sample = examples(inp)[0][0]
+    assert all(v.verdict == "CHECKER_ERROR" for v in j.judge(sample).values())
+    assert j.checker_failures
+    code, _ = s.invoke(spec.repair_checker, f"### checker.py\n```python\n{good}\n```", task, j.checker_failures,
+                       lambda *a, **k: None)
+    assert code and path.read_text(encoding="utf-8") == code
+    assert _json.loads(artifact_path(task, SPEC_FILE).read_text())["checker_rev"] == 1
+    j.reload_checker()
+    assert j.checker_rev == 1 and not j.checker_failures
+    assert all(v.verdict != "CHECKER_ERROR" for v in j.judge(sample).values())
+
+
 def test_writer_sees_input_format_from_example(cli_repo):
     """Writer не видит примеров целиком, но видит первый вход как образец формата."""
     from agent.agents.context import generator_context
__PAYLOAD_V5__
diff --git a/agent/judge/__init__.py b/agent/judge/__init__.py
index e5d6470..67fb4c6 100644
--- a/agent/judge/__init__.py
+++ b/agent/judge/__init__.py
@@ -2,12 +2,12 @@
 from agent.config import CORRECT_TL, CXX_COMPAT, CXXFLAGS, OUT_LIMIT, TLE_REF_MAX, VALIDATOR_TIMEOUT, WRONG_TL
 from agent.problem import input_limit, limits
 from .core import Judge, Verdict, task_validator, validate_input
-from .sandbox import BUILD, CXX, HACKS, PYTHON, TLE_MARGIN, TOOL_ENV, Run, command, last_line, run, same_tokens
+from .sandbox import BUILD, CXX, HACKS, PYTHON, TLE_MARGIN, TOOL_ENV, Run, canonical_test, command, last_line, run, same_tokens

 __all__ = [
     "BUILD", "CORRECT_TL", "CXX", "CXX_COMPAT", "CXXFLAGS", "HACKS", "OUT_LIMIT", "PYTHON", "TLE_MARGIN",
     "TLE_REF_MAX", "TOOL_ENV", "VALIDATOR_TIMEOUT", "WRONG_TL", "Judge", "Run", "Verdict", "command",
-    "input_limit", "last_line", "limits", "main", "run", "same_tokens", "task_validator", "validate_input",
+    "canonical_test", "input_limit", "last_line", "limits", "main", "run", "same_tokens", "task_validator", "validate_input",
 ]


diff --git a/agent/judge/core.py b/agent/judge/core.py
index 1cbcc1e..a8a67d5 100644
--- a/agent/judge/core.py
+++ b/agent/judge/core.py
@@ -16,6 +16,16 @@ from agent.problem import found_test, input_limit, limits, readable_artifact, so
 from .sandbox import HACKS, PYTHON, TLE_MARGIN, TOOL_ENV, Run, command, last_line, run, same_tokens


+LAYOUTS = (0, 1, 2)  # раскладка вывода для checker'а: как есть / токен в строке / все токены в одной строке
+
+
+def reflow(text: str, layout: int) -> str:
+    if layout == 0:
+        return text
+    tokens = text.split()
+    return ("\n" if layout == 1 else " ").join(tokens) + "\n"
+
+
 # Причина отказа валидатора, которая говорит о размере всего входа, а не о величине из условия.
 _SIZE_REASON = re.compile(r"input[ _-]?(?:size|too|is too|exceed)|size[ _-]?(?:exceed|limit)|too (?:large|long|big)|"
                           r"\b(?:\d+\s*)?(?:MB|Mb|KB|МБ|Мб|КБ)\b|bytes?\b|байт|мегабайт|размер входа|размер ввода",
@@ -218,25 +228,44 @@ class Judge:
             bad = f"эталон съел {ref.mem_mb:.0f} МиБ при ML {self.ml:.0f}"
         if bad:
             return {k: Verdict("BAD_TEST", bad, ref_cpu=ref.cpu, valid=valid) for k in ks}
+        layout = 0
         if self.check:
-            try:
-                ok = self.check(inp, ref.out, ref.out)
-            except Exception as e:  # noqa: BLE001
-                ok, bad = False, f"{type(e).__name__}: {e}"
+            ok, bad = self._checks(inp, ref.out, ref.out, 0)
             if not ok:
+                # checker от модели часто разбирает вывод по строкам, а эталон печатает список в одну строку (задача
+                # 4 финала). Настоящий checker читает токены, поэтому пробуем тот же ответ в другой раскладке.
+                layout = next((h for h in LAYOUTS[1:] if self._checks(inp, ref.out, ref.out, h)[0]), None)
+            if layout is None:
                 self._note_checker_failure(inp, ref.out)
                 why = f"checker отверг вывод эталона {bad or ''}".strip()
                 return {k: Verdict("CHECKER_ERROR", why, ref_cpu=ref.cpu, valid=valid) for k in ks}

-        return {**broken, **{k: self._one(k, inp, ref, valid) for k in ks}}
+        return {**broken, **{k: self._one(k, inp, ref, valid, layout) for k in ks}}

-    def _one(self, k: str, inp: str, ref: Run, valid: bool | None) -> Verdict:
-        first = self._run_once(k, inp, ref, valid)
+    def _checks(self, inp: str, out: str, ref: str, layout: int) -> tuple[bool, str]:
+        """(принял ли checker out, текст исключения) после перекладки out и ref в раскладку layout."""
+        try:
+            return bool(self.check(inp, reflow(out, layout), reflow(ref, layout))), ""
+        except Exception as e:  # noqa: BLE001
+            return False, f"{type(e).__name__}: {e}"
+
+    def _accepted(self, inp: str, out: str, ref: str, layout: int) -> tuple[bool, str]:
+        """WA только если вывод отвергнут во всех раскладках, в которых checker принимает эталон."""
+        ok, err = self._checks(inp, out, ref, layout)
+        if ok:
+            return True, ""
+        for h in LAYOUTS:
+            if h != layout and self._checks(inp, ref, ref, h)[0] and self._checks(inp, out, ref, h)[0]:
+                return True, ""
+        return False, err
+
+    def _one(self, k: str, inp: str, ref: Run, valid: bool | None, layout: int = 0) -> Verdict:
+        first = self._run_once(k, inp, ref, valid, layout)
         if first.verdict == "RE" and "EOFError" in first.why:
             # Python-решение упало, дочитывая строку, которой во входе нет (например, N = 0 без пустой второй строки).
             # Тест-система так не падает: на финале «0\n» против 1-2..1-5 получил «Неудачный взлом». Засчитываем RE,
             # только если решение падает и тогда, когда в конце входа есть пустая строка.
-            padded = self._run_once(k, inp + "\n", ref, valid)
+            padded = self._run_once(k, inp + "\n", ref, valid, layout)
             if padded.verdict != "RE":
                 padded.verdict = "UNSURE"
                 padded.why = ("RE только из-за отсутствия пустой строки в конце входа (EOFError); "
@@ -246,7 +275,7 @@ class Judge:
             return first

         for attempt in range(1, JUDGE_TLE_REPEATS + 1):
-            repeat = self._run_once(k, inp, ref, valid)
+            repeat = self._run_once(k, inp, ref, valid, layout)
             if repeat.verdict != "TLE":
                 detail = f" ({repeat.why})" if repeat.why else ""
                 repeat.why = (f"TLE не подтвердился: первый CPU {first.cpu:.3f} с, "
@@ -256,7 +285,7 @@ class Judge:
         first.why += ", TLE подтвердился в трёх повторах"
         return first

-    def _run_once(self, k: str, inp: str, ref: Run, valid: bool | None) -> Verdict:
+    def _run_once(self, k: str, inp: str, ref: Run, valid: bool | None, layout: int = 0) -> Verdict:
         w = run(self.wrong[k], inp, self.tl * WRONG_TL)
         mem = round(w.mem_mb, 1) if w.mem_mb is not None else None
         v = Verdict("OK", cpu=round(w.cpu, 3), mem_mb=mem, ref_cpu=round(ref.cpu, 3), valid=valid)
@@ -285,10 +314,9 @@ class Judge:
             return v

         if self.check:
-            try:
-                ok = bool(self.check(inp, w.out, ref.out))
-            except Exception as e:  # noqa: BLE001  вывод неправильного не парсится = WA
-                ok, v.why = False, f"checker: {type(e).__name__}: {e}"
+            ok, err = self._accepted(inp, w.out, ref.out, layout)
+            if err:  # вывод неправильного не парсится = WA
+                v.why = f"checker: {err}"
         else:
             ok = same_tokens(w.out, ref.out)
         if not ok:
diff --git a/agent/judge/sandbox.py b/agent/judge/sandbox.py
index 7dc4e45..de94e63 100644
--- a/agent/judge/sandbox.py
+++ b/agent/judge/sandbox.py
@@ -202,3 +202,14 @@ def last_line(s: str) -> str:

 def same_tokens(out: str, ref: str) -> bool:
     return out.split() == ref.split()
+
+
+def canonical_test(inp: str) -> str:
+    """Тест в каноническом виде: без пробелов в конце строк и без пустых строк в конце, ровно один перевод строки.
+
+    Тест-система проверяет формат строго: 3-4 и 3-5 финала с лишней пустой строкой в конце получили «Некорректный
+    тест», а такие же тесты 3-1..3-3 с одним переводом строки были засчитаны."""
+    lines = [line.rstrip(" \t\r") for line in inp.replace("\r\n", "\n").split("\n")]
+    while lines and not lines[-1]:
+        lines.pop()
+    return "\n".join(lines) + "\n" if lines else ""
diff --git a/agent/pack.py b/agent/pack.py
index de0e607..86b54fd 100644
--- a/agent/pack.py
+++ b/agent/pack.py
@@ -19,7 +19,7 @@ from pathlib import Path

 from agent.config import PROBLEMS_DIR, SUBMISSION_ARCHIVE
 from agent.services import manifest
-from agent.judge import task_validator, validate_input
+from agent.judge import canonical_test, task_validator, validate_input
 from agent.problem import all_found, input_limit


@@ -71,9 +71,14 @@ def collect(problems: Path, tasks: list[str] | None = None, accepted_only: bool


 def write_zip(out: Path, files: list[Path]) -> None:
+    """В архив идёт канонический текст теста: лишняя пустая строка в конце = «Некорректный тест» (3-4, 3-5)."""
     with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
         for f in files:
-            z.write(f, arcname=f.name)
+            raw = f.read_bytes().decode("utf-8", "replace")
+            fixed = canonical_test(raw)
+            if fixed != raw:
+                print(f"{f.name}: убрал пробелы/пустые строки в конце")
+            z.writestr(f.name, fixed)


 def main(argv: list[str] | None = None) -> int:
diff --git a/agent/prompts/checker_repair.md b/agent/prompts/checker_repair.md
index 65420bb..8d5298c 100644
--- a/agent/prompts/checker_repair.md
+++ b/agent/prompts/checker_repair.md
@@ -17,5 +17,6 @@
 - `def check(inp: str, out: str, ref: str) -> bool`: inp — тест, out — проверяемый вывод, ref — вывод эталона на этом тесте.
 - True, только если out — правильный ответ по условию. Оптимизируемую величину (число, длину, стоимость) сравни с той же величиной в ref; если ответа нет по ref, out тоже должен сказать, что ответа нет.
 - Затем проверь допустимость самого ответа ровно по тексту условия и самым простым способом. Не добавляй проверок «по смыслу», которые условие не требует или которые следуют из других проверок.
+- Разбирай out и ref как последовательность токенов (`split()`), а не по строкам: частая ошибка — ждать каждое число на отдельной строке, когда эталон печатает их в одну строку.
 - Ничего не печатай; неверный формат out — False.
 Выведи строку `### checker.py` и под ней один блок ```python с полным кодом, без пояснений.
diff --git a/agent/prompts/spec.md b/agent/prompts/spec.md
index 0bb690c..6870fad 100644
--- a/agent/prompts/spec.md
+++ b/agent/prompts/spec.md
@@ -34,5 +34,6 @@ inp: тест; out: проверяемый вывод; ref: вывод прав
 - Если ответ описывает действия или путь, проигрывай их строго по одному в том порядке, как они записаны, и применяй каждое действие в тот момент, когда оно происходит по условию (не откладывай до конца блока).
 - Если условие требует оптимальный ответ, сравни величину, которую надо оптимизировать (длину, стоимость, число шагов), с той же величиной в ref: ref заведомо оптимален.
 - Не запрещай ничего, что не запрещено условием (например, несколько однотипных действий подряд).
+- Разбирай out и ref как последовательность токенов (`split()`), а не по строкам: решения печатают список и в одну строку, и по одному числу в строке, и тест-система принимает оба варианта.
 - Проверяй минимальный набор свойств, который требует условие. Не добавляй проверок «по смыслу» (связность, порядок номеров, формат чисел строже условия): лишняя проверка отвергнет правильный ответ. Сначала сравни оптимизируемую величину с ref, потом проверь допустимость самого ответа простейшим способом.
 - Комментарии короткие, без рассуждений в коде.
diff --git a/agent/services/executor.py b/agent/services/executor.py
index e96fe1d..dfd7a83 100644
--- a/agent/services/executor.py
+++ b/agent/services/executor.py
@@ -9,7 +9,7 @@ from pathlib import Path

 from agent.config import (BATCHES_PER_WORKER, DUP_STOP_COUNT, DUP_TEST_RATIO, FIRST_BATCH_SIZE, GEN_TIMEOUT,
                           INVALID_SAMPLE_CHARS, INVALID_STOP_TESTS, SINGLE_TEST_DUP_LIMIT, TLE_CONFIRM_RUNS)
-from agent.judge import PYTHON, TOOL_ENV, Judge, last_line, run
+from agent.judge import PYTHON, TOOL_ENV, Judge, canonical_test, last_line, run
 from agent.models import Hypothesis, HypResult
 from agent.services.gen_prep import prepare_generator, repair_stdlib_imports

@@ -76,12 +76,13 @@ def execute(j: Judge, code: str, name: str, primary: str | None, broken: set, wo
         g = run([PYTHON, str(gen), str(seed)], "", GEN_TIMEOUT, env=TOOL_ENV, out_limit=generated_limit)
         if g.status != "OK" or not g.out.strip():
             return seed, None, f"{g.status}: {last_line(g.err) or 'пустой вывод'}", None
-        digest = hashlib.sha1(g.out.encode()).digest()
+        out = canonical_test(g.out)  # судим и сохраняем ровно то, что пройдёт строгий формат тест-системы
+        digest = hashlib.sha1(out.encode()).digest()
         with seen_lock:
             if digest in seen:
-                return seed, g.out, "dup", None
+                return seed, out, "dup", None
             seen.add(digest)
-        return seed, g.out, None, j.judge(g.out, ks)
+        return seed, out, None, j.judge(out, ks)

     seed = first_seed - 1
     last = first_seed - 1 + max_tests
diff --git a/tests/golden/raw/prompts/CHECKER_REPAIR.md b/tests/golden/raw/prompts/CHECKER_REPAIR.md
index 65420bb..8d5298c 100644
--- a/tests/golden/raw/prompts/CHECKER_REPAIR.md
+++ b/tests/golden/raw/prompts/CHECKER_REPAIR.md
@@ -17,5 +17,6 @@
 - `def check(inp: str, out: str, ref: str) -> bool`: inp — тест, out — проверяемый вывод, ref — вывод эталона на этом тесте.
 - True, только если out — правильный ответ по условию. Оптимизируемую величину (число, длину, стоимость) сравни с той же величиной в ref; если ответа нет по ref, out тоже должен сказать, что ответа нет.
 - Затем проверь допустимость самого ответа ровно по тексту условия и самым простым способом. Не добавляй проверок «по смыслу», которые условие не требует или которые следуют из других проверок.
+- Разбирай out и ref как последовательность токенов (`split()`), а не по строкам: частая ошибка — ждать каждое число на отдельной строке, когда эталон печатает их в одну строку.
 - Ничего не печатай; неверный формат out — False.
 Выведи строку `### checker.py` и под ней один блок ```python с полным кодом, без пояснений.
diff --git a/tests/golden/raw/prompts/SPEC.md b/tests/golden/raw/prompts/SPEC.md
index 0bb690c..6870fad 100644
--- a/tests/golden/raw/prompts/SPEC.md
+++ b/tests/golden/raw/prompts/SPEC.md
@@ -34,5 +34,6 @@ inp: тест; out: проверяемый вывод; ref: вывод прав
 - Если ответ описывает действия или путь, проигрывай их строго по одному в том порядке, как они записаны, и применяй каждое действие в тот момент, когда оно происходит по условию (не откладывай до конца блока).
 - Если условие требует оптимальный ответ, сравни величину, которую надо оптимизировать (длину, стоимость, число шагов), с той же величиной в ref: ref заведомо оптимален.
 - Не запрещай ничего, что не запрещено условием (например, несколько однотипных действий подряд).
+- Разбирай out и ref как последовательность токенов (`split()`), а не по строкам: решения печатают список и в одну строку, и по одному числу в строке, и тест-система принимает оба варианта.
 - Проверяй минимальный набор свойств, который требует условие. Не добавляй проверок «по смыслу» (связность, порядок номеров, формат чисел строже условия): лишняя проверка отвергнет правильный ответ. Сначала сравни оптимизируемую величину с ref, потом проверь допустимость самого ответа простейшим способом.
 - Комментарии короткие, без рассуждений в коде.
diff --git a/tests/golden/rendered/spec.md b/tests/golden/rendered/spec.md
index f30940d..ff767ba 100644
--- a/tests/golden/rendered/spec.md
+++ b/tests/golden/rendered/spec.md
@@ -84,5 +84,6 @@ inp: тест; out: проверяемый вывод; ref: вывод прав
 - Если ответ описывает действия или путь, проигрывай их строго по одному в том порядке, как они записаны, и применяй каждое действие в тот момент, когда оно происходит по условию (не откладывай до конца блока).
 - Если условие требует оптимальный ответ, сравни величину, которую надо оптимизировать (длину, стоимость, число шагов), с той же величиной в ref: ref заведомо оптимален.
 - Не запрещай ничего, что не запрещено условием (например, несколько однотипных действий подряд).
+- Разбирай out и ref как последовательность токенов (`split()`), а не по строкам: решения печатают список и в одну строку, и по одному числу в строке, и тест-система принимает оба варианта.
 - Проверяй минимальный набор свойств, который требует условие. Не добавляй проверок «по смыслу» (связность, порядок номеров, формат чисел строже условия): лишняя проверка отвергнет правильный ответ. Сначала сравни оптимизируемую величину с ref, потом проверь допустимость самого ответа простейшим способом.
 - Комментарии короткие, без рассуждений в коде.
diff --git a/tests/test_behavior.py b/tests/test_behavior.py
index 1adb755..c60ba6d 100644
--- a/tests/test_behavior.py
+++ b/tests/test_behavior.py
@@ -424,3 +424,14 @@ def test_verdicts_cli_respects_problems_dir(cli_repo, monkeypatch):
     assert (cli_repo / "problems" / "submission.json").read_bytes() == online
     assert (cli_repo / "final" / "4" / "found" / "4-2.in.fail").exists()
     assert json.loads((cli_repo / "final" / "submission.json").read_text())["tests"]["4-2.in"] == "rejected"
+
+
+def test_canonical_test_and_checker_layouts(tmp_path):
+    """Лишняя пустая строка в конце = «Некорректный тест» (3-4, 3-5); checker по строкам не должен ронять WA задачи."""
+    from agent.judge import canonical_test
+    from agent.judge.core import reflow
+
+    assert canonical_test("4 1\n1 5 2 3 B  \n\n\n") == "4 1\n1 5 2 3 B\n"
+    assert canonical_test("0\n") == "0\n"
+    assert reflow("YES\n2\n1 2\n", 1) == "YES\n2\n1\n2\n"
+    assert reflow("YES\n2\n1\n2\n", 2) == "YES 2 1 2\n"
