#!/usr/bin/env bash
# Одна команда: окружение → приём задач → агент (--critic, 3 раунда) с автоотправкой → досылка и архив.
#
#   ./run.sh <задачи> [<задачи> ...] [-- <флаги python -m agent>]
#
# <задачи>: папка с задачами (N/statement.md, N-correct.*, N-1.* …), папка одной задачи или архив .zip/.tar.gz.
# Ключи берутся из окружения или из .env рядом со скриптом:
#   TEAM_API_KEY  ключ LLM API (обязателен);
#   HACK_TOKEN    ключ тест-системы для client.py (если не задан, берётся TEAM_API_KEY);
#   NO_SUBMIT=1   не отправлять, только найти тесты и собрать архив.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

say() { printf '\033[1m[run.sh]\033[0m %s\n' "$*"; }
die() { printf '\033[31m[run.sh] %s\033[0m\n' "$*" >&2; exit 1; }

INPUTS=()
AGENT_ARGS=()
while (($#)); do
  if [[ "$1" == "--" ]]; then shift; AGENT_ARGS=("$@"); break; fi
  INPUTS+=("$(cd "$(dirname "$1")" 2>/dev/null && pwd)/$(basename "$1")")
  shift
done
((${#INPUTS[@]})) || die "укажите задачи: ./run.sh <папка|архив> [...] [-- флаги агента]"

# --- ключи -----------------------------------------------------------------------------------------
if [[ -f .env ]]; then set -a; . ./.env; set +a; fi
[[ -n "${TEAM_API_KEY:-}" ]] || die "не задан TEAM_API_KEY: export TEAM_API_KEY=... или строка TEAM_API_KEY=... в .env"
if [[ -z "${HACK_TOKEN:-}" && -z "${HACK_TOKEN_FILE:-}" && ! -f .secrets/participant.token ]]; then
  export HACK_TOKEN="$TEAM_API_KEY"
  say "HACK_TOKEN не задан, для client.py использую TEAM_API_KEY"
fi
export PYTHONINTMAXSTRDIGITS=0 LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1

# --- Python и компилятор ---------------------------------------------------------------------------
PY_SYS="${PYTHON:-}"
if [[ -z "$PY_SYS" ]]; then
  for c in python3.12 python3.13 python3.11 python3; do
    if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
      PY_SYS="$(command -v "$c")"; break
    fi
  done
fi
[[ -n "$PY_SYS" ]] || die "нужен Python 3.11+ (в тест-системе 3.12): задайте PYTHON=/путь/к/python3.12"
command -v "${CXX:-g++}" >/dev/null || say "ВНИМАНИЕ: нет ${CXX:-g++}, задачи с решениями на C++ не проверить (CXX=... задаёт компилятор)"

# --- виртуальное окружение -------------------------------------------------------------------------
VENV="$ROOT/.venv"
STAMP="$VENV/.requirements.sha1"
REQ_HASH="$(sha1sum requirements.txt 2>/dev/null || shasum requirements.txt)"; REQ_HASH="${REQ_HASH%% *}"
if [[ ! -x "$VENV/bin/python" ]]; then
  say "создаю .venv на $("$PY_SYS" --version)"
  "$PY_SYS" -m venv "$VENV" 2>/dev/null || { rm -rf "$VENV"; true; }
fi
if [[ -x "$VENV/bin/python" ]]; then
  if [[ "$(cat "$STAMP" 2>/dev/null)" != "$REQ_HASH" ]]; then
    say "ставлю зависимости (requirements.txt)"
    "$VENV/bin/python" -m pip install -q --disable-pip-version-check -r requirements.txt
    echo "$REQ_HASH" > "$STAMP"
  fi
  PY="$VENV/bin/python"
elif "$PY_SYS" -c 'import openai, dotenv' 2>/dev/null; then
  say "venv недоступен, зависимости уже стоят в системном Python: использую его"
  PY="$PY_SYS"
else
  die "не удалось создать venv. Ubuntu/Debian: sudo apt install python3-venv, или вручную: $PY_SYS -m pip install -r requirements.txt"
fi

# --- client.py организаторов ----------------------------------------------------------------------
if [[ ! -f client.py ]]; then
  say "нет client.py, скачиваю с сайта контеста"
  curl -fsS "${HACK_SERVER:-https://hack-contest.hse-hack-club.ru}/client.py" -o client.py \
    || die "не скачал client.py: положите его рядом с run.sh"
fi

# --- задачи ----------------------------------------------------------------------------------------
PROBLEMS="$("$PY" -m agent.intake "${INPUTS[@]}")" || die "не удалось разобрать вход"
say "задачи: $PROBLEMS ($(ls -d "$PROBLEMS"/*/ | xargs -n1 basename | sort -n | tr '\n' ' '))"

SUBMIT=()
if [[ -z "${NO_SUBMIT:-}" ]]; then
  export SUBMIT_CMD="'$PY' '$ROOT/client.py' submit {zip}"
  SUBMIT=(--submit)
fi

# --- агент -----------------------------------------------------------------------------------------
set +e
# ${a[@]+"${a[@]}"}: пустой массив под set -u в bash 3.2 (macOS)
# Режим сдачи: Критик проверяет гипотезы Аналитика, 3 раунда на пару. Флаги после -- идут позже и перекрывают.
DEFAULT_ARGS=(--critic --rounds 3)
"$PY" -m agent --problems "$PROBLEMS" "${DEFAULT_ARGS[@]}" ${SUBMIT[@]+"${SUBMIT[@]}"} ${AGENT_ARGS[@]+"${AGENT_ARGS[@]}"}
CODE=$?
set -e
[[ $CODE -eq 0 || $CODE -eq 2 ]] || say "агент завершился с кодом $CODE, отправляю то, что уже найдено"

# Агент сам отправляет после фазы 0 и каждого раунда. Досылаем, только если он упал или последняя отправка
# не прошла (сеть, сервер), выдержав 30 секунд между посылками.
last_submit_failed() {
  local log; log="$(ls -td runs/agent-*/ 2>/dev/null | head -1)log.jsonl"
  [[ -f "$log" ]] || return 0
  "$PY" - "$log" <<'PYEOF'
import json, sys
ev = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
sub = [e for e in ev if e.get("kind") == "submit"]
sys.exit(0 if sub and (sub[-1].get("returncode") != 0 or "error" in sub[-1]) else 1)
PYEOF
}
if [[ -z "${NO_SUBMIT:-}" ]] && { [[ $CODE -ne 0 && $CODE -ne 2 ]] || last_submit_failed; }; then
  say "досылаю найденное через 30 с"
  sleep 30
  "$PY" -m agent.submit --problems "$PROBLEMS" || say "досылка не удалась: повторите ./run.sh с теми же задачами"
fi
ZIP="$ROOT/submit-$(basename "$PROBLEMS").zip"
"$PY" -m agent.pack --problems "$PROBLEMS" -o "$ZIP" >/dev/null 2>&1 \
  && say "архив всех найденных тестов: $ZIP" || true
say "контртесты: $PROBLEMS/<N>/found/, лог: runs/agent-*/log.jsonl, прогресс: $PY client.py progress"
exit $CODE
