"""Структурированная гипотеза и телеметрия её исполнения."""
from dataclasses import dataclass, field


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
    invalid_sample: str = ""                       # начало первого недопустимого теста: ремонт видит, что не так
    bad_why: str = ""
    needs_repair: bool = False
    repair_reason: str = ""
    seconds: float = 0.0
    stop: str = ""
    via: str = ""                                  # writer / oneshot / repair / around: каким шагом получен генератор
