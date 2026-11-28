"""Таблица статусов пар и прогресса для пакетного прогона."""


def format_table(title: str, judges, status, broken_by_task, wanted, total_tokens: int, budget_limit: int) -> str:
    ks = sorted({k for _, k in status} | {k for n, j in judges.items() for k in j.wrong if wanted(n, k)}, key=int)
    lines = [f"\n== {title}", "задача " + "".join(f"{k:>8}" for k in ks)]
    for n in sorted(judges, key=lambda s: int(s) if s.isdigit() else 0):
        cells = []
        for k in ks:
            st = status.get((n, k), "")
            cells.append(st if st else ("·" if k in judges[n].wrong and wanted(n, k) else ""))
        lines.append(f"{n:<7}" + "".join(f"{c:>8}" for c in cells))
    broken = sum(len(b) for b in broken_by_task.values())
    pairs = sum(sum(wanted(n, k) for k in j.wrong) + sum(wanted(n, k) for k in j.broken)
                for n, j in judges.items())
    budget = f" / {budget_limit}" if budget_limit else ""
    lines.append(f"взломано {broken}/{pairs}; токенов {total_tokens}{budget}. "
                 f"WA/RE/TLE = найдено сейчас (* попутно), было = из found/, rN = держится после N раундов")
    return "\n".join(lines)
