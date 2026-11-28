"""Перепроверка существующих контртестов по статусу манифеста."""
from agent.judge import Judge
from agent.problem import found_test
from agent.services import manifest


def recheck_found(j: Judge, targets: list[str], submission: manifest.CandidateManifest, *,
                  retry_found: bool, broken: set, fresh_memory: set, overwrite_found: set,
                  status_by_pair: dict, log) -> None:
    n = j.n
    for k in targets:
        f = found_test(j.task, k)
        status = manifest.status_of(f, submission.tests) or "untracked"  # новый тест после отказа = candidate
        # Статусы в problems/submission.json: accepted — засчитан системой, candidate — наш проверенный взлом,
        # ещё не сдан или без вердикта, rejected — система отвергла (тест уже переименован verdicts.py).
        if retry_found:
            if f.exists():
                log(f"[{n}-{k}] found/{f.name}: статус {status}, --retry-found: атакуем заново")
            fresh_memory.add((n, k))
            continue
        if status == "rejected":
            fresh_memory.add((n, k))  # прошлые рассуждения привели к отвергнутому тесту
            if f.exists():
                overwrite_found.add(k)
            continue
        if status == "accepted":
            # Вердикт системы главнее нашего судьи: пару не перепроверяем и тест не трогаем.
            broken.add(k)
            status_by_pair[(n, k)] = "было"
            if not f.exists():
                log(f"[{n}-{k}] accepted, но found/{f.name} нет: верни файл, иначе pack его не соберёт")
            continue
        if not f.exists():
            continue
        v = j.judge(f.read_bytes().decode(), [k])[k]
        if v.hack:  # candidate или тест без статуса: закрывает пару, пока система не сказала иначе
            broken.add(k)
            status_by_pair[(n, k)] = "было"
            submission.record_candidate(n, k, str(f))
        else:
            f.rename(f.with_name(f.name + ".bad"))
            log(f"[{n}] found/{f.name}: теперь {v.verdict} ({v.why[:80]}), переименовал в .bad")
            fresh_memory.add((n, k))
