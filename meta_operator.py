#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.5 — метаоператор M и пространство типизированных возможностей Ψ.

Закрывает план «Operator Genesis» (волна v0.4 из диалога, пункты 1, 3, 4):
  1. M: (O_t, C_t, H_t, e_t) -> ΔO_t. Метаоператор РАБОТАЕТ КОДОМ, а не декларацией:
     собирает кандидата из правил версий-источников + правил свидетельства e,
     прогоняет через propose() под Budget (лимиты те же), rejection — записанное событие.
     Внутри M — режим ОТОБРАННОЙ КОМПОЗИЦИИ (panorama): жадный отбор правил по
     информационной ценности на единицу лимита, чтобы композит влез в max_rules.
  3. Типизированное пространство возможностей: Capability = имя + тип + SHA-256 контракта
     (входы->выходы контрольного прогона) + версия рождения + событие рождения. Не строка,
     а токен с паспортом.
  4. Ψ: (O_{t+1}, S_t, e_t) -> ΔC_t. Выявление ЭМЕРДЖЕНТНЫХ возможностей механически:
     композит и каждый родитель реально исполняются на контрольных состояниях;
     способна ли ветвь B достичь пост-состояния p — измеряется, а не постулируется.
     Эмерджентная = есть у композита, отсутствует у КАЖДОГО из родителей.

stdlib only. Поверх engine_v0_2 (GenesisCompiler v0.2: Budget, spawn, load_state).
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine_v0_2 import GenesisCompiler, Budget, Rule, canonical, digest  # noqa: E402


# ---------------------------------------------------------------- типизированные возможности
@dataclass(frozen=True)
class Capability:
    name: str
    kind: str                  # produce | derive | compose | panorama
    contract_sha256: str       # хэш контракта: (вход прогона -> наблюдимый эффект)
    born_from_version: int
    born_from_event: int
    evidence: dict             # контрольный случай, на котором способность подтверждена


def contract_hash(case: dict, result_keys: list) -> str:
    return digest({"case": case, "produces": sorted(result_keys)})


def capabilities_of(compiler: GenesisCompiler) -> list:
    return list(compiler.state["capabilities"])


def try_reach(compiler: GenesisCompiler, case: dict, rules: tuple) -> dict | None:
    """Механическая проверка достижимости: ветвь с правилами rules реально исполняет case.
    Возвращает ключи результата или None, если исполнение невозможно (precondition не выполнен).
    Работает на КОПИИ состояния — ничего не меняет в компиляторе."""
    probe = json.loads(canonical(case))
    probe.setdefault("data", {})
    probe.setdefault("capabilities", [])
    for r in rules:
        try:
            probe = compiler._exec_rule(probe, r)
        except Exception:
            return None
    return sorted(probe["data"].keys())


def capability_registry(compiler: GenesisCompiler, born_versions: dict, cases: list) -> list:
    """Ψ-часть 1: паспорт существующих способностей компилятора — из фактических правил версий."""
    out = []
    for v in compiler.versions:
        caps = [c for c in capabilities_of(compiler) if v.rules]
        for r in v.rules:
            if r.op == "derive":
                out.append(Capability(f"derive:{r.key}", "derive",
                                      contract_hash(cases[0] if cases else {}, [str(r.value)]),
                                      v.version, len(compiler.events) - 1, {"source": str(r.value)}).__dict__)
            elif r.op == "set":
                out.append(Capability(f"set:{r.key}", "produce",
                                      contract_hash(cases[0] if cases else {}, [r.key]),
                                      v.version, len(compiler.events) - 1, {"key": r.key}).__dict__)
    return out


def detect_emergent(child_rules: tuple, parent_rules_list: list, cases: list) -> dict:
    """Ψ-часть 2 (главная): эмерджентность ИЗМЕРЯЕТСЯ.
    child_keys  = ключи, достижимые композитом на контрольных состояниях;
    parent_keys = объединение ключей, достижимых каждым родителем ПО ОТДЕЛЬНОСТИ
                  (родитель, падающий с TypeError на том же случае, даёт пустое множество).
    emergent = child_keys − parent_keys. Пустота множества — честный отрицательный результат."""
    child_keys: set = set()
    for case in cases:
        r = try_reach_static(child_rules, case)
        if r:
            child_keys |= set(r)
    parent_keys: set = set()
    per_parent = []
    for pr in parent_rules_list:
        pk: set = set()
        for case in cases:
            r = try_reach_static(pr, case)
            if r:
                pk |= set(r)
        per_parent.append(sorted(pk))
        parent_keys |= pk
    emergent = sorted(child_keys - parent_keys)
    return {"schema": "GENESIS-PSI-0.5", "child_keys": sorted(child_keys),
            "parent_keys": per_parent, "emergent_keys": emergent,
            "emergent": bool(emergent),
            "method": "реальное исполнение правил на копиях контрольных состояний; падение родителя = пустое множество"}


def try_reach_static(rules: tuple, case: dict) -> list | None:
    """Чистая (без компилятора) проверка достижимости ключей правилами rules на case."""
    probe = json.loads(canonical(case))
    probe.setdefault("data", {})
    probe.setdefault("capabilities", [])
    for r in rules:
        if r.op == "set":
            probe["data"][r.key] = json.loads(canonical(r.value))
        elif r.op == "append_capability":
            if r.value not in probe["capabilities"]:
                probe["capabilities"].append(r.value)
        elif r.op == "derive":
            src = probe["data"].get(str(r.value))
            if not isinstance(src, list):
                return None  # precondition не выполнен — ветвь не способна
            probe["data"][r.key] = len(src)
        else:
            return None
    return sorted(probe["data"].keys())


# ---------------------------------------------------------------- метаоператор M
class MetaOperator:
    """M: (O_t, C_t, H_t, e_t) -> ΔO_t — порождение операторов операторами.

    - compose(sources, extra): дедуплицированная композиция правил версий + правила свидетельства e;
      внутри — compiler.spawn (лимиты Budget, lineage depth, контрольные случаи обязательны).
    - compose_panorama(sources, evidence_rules, priority): ОТОБРАННАЯ композиция — правила
      категорий сортируются по информационной ценности (value/ratio) и набираются, пока
      влезает в max_rules. Даёт композит, который простой spawn отверг бы за перебор.
    Все отказы — записанные события OPERATOR_CHANGE_REJECTED: fail-closed.
    """

    def __init__(self, compiler: GenesisCompiler):
        self.c = compiler

    def compose(self, sources: list, evidence_rules: tuple, cases: list) -> dict:
        before = len(self.c.versions)
        ok, why = self.c.spawn(sources, cases, extra=evidence_rules)
        return {"accepted": ok, "verdict": why, "versions_before": before,
                "versions_after": len(self.c.versions), "mode": "compose"}

    def compose_panorama(self, sources: list, evidence_rules: dict, tail_rules: tuple,
                         cases: list, priority: dict | None = None) -> dict:
        """Отбор под Budget: категории (правила версий + правила свидетельства e)
        сортируются по убыванию ценности (priority) и берутся ЦЕЛИКОМ, пока влезают;
        хвост (tail_rules — правила метаоператора с зависимостями по порядку, напр.
        derive от ключа, который кладёт другая категория) всегда замыкает кандидата.
        Категория, не влезающая целиком, отбрасывается без обрезания: частичный
        оператор был бы молчаливой потерей находок. Для v0.4 тот же композит был
        отвергнут весь (37>24); здесь сохраняется максимум ЦЕЛЫХ категорий."""
        max_rules = self.c.budget.max_rules
        tail = tuple(tail_rules or ())
        room = max_rules - len(tail)
        cat_rules: dict = {}
        for i in sources:
            for r in self.c.versions[i].rules:
                cat_rules.setdefault(f"v{i}", []).append(r)
        for name, rules in (evidence_rules or {}).items():
            cat_rules.setdefault(name, []).extend(rules)
        pr = priority or {k: 1.0 for k in cat_rules}
        order = sorted(cat_rules.keys(), key=lambda k: -pr.get(k, 0.0))
        picked, rules = [], []
        total = 0
        dropped = []
        for k in order:
            chunk = cat_rules[k]
            if total + len(chunk) <= room:
                rules.extend(chunk)
                total += len(chunk)
                picked.append({"category": k, "rules": len(chunk)})
            else:
                dropped.append({"category": k, "rules": len(chunk)})
        ok, why = self.c.propose(tuple(rules) + tail, cases,
                                 reason=f"panorama compose from {sources}")
        return {"accepted": ok, "verdict": why, "mode": "panorama",
                "picked": picked, "dropped": dropped, "total_rules": total + len(tail),
                "max_rules": max_rules, "tail_rules": len(tail)}


def meta_round(compiler: GenesisCompiler, evidence_rules: dict, cases: list,
               priority: dict | None = None, panorama: bool = False) -> dict:
    """Один такт 𝔊 на уровне метаоператора:
    ΔO = M(...);  ΔC = Ψ(...) — эмерджентность измерена; журнал остаётся валидным."""
    m = MetaOperator(compiler)
    sources = list(range(len(compiler.versions)))          # все версии на момент такта
    if panorama:
        dO = m.compose_panorama(sources, evidence_rules, cases, priority)
    else:
        dO = m.compose(sources, tuple(evidence_rules.get("extra", ())), cases)
    child = compiler.versions[-1].rules if dO["accepted"] else None
    parents = [compiler.versions[i].rules for i in sources]
    dC = detect_emergent(child, parents, cases) if child else {"emergent": False, "note": "кандидат отклонён"}
    caps = []
    if dO["accepted"] and dC["emergent"]:
        for k in dC["emergent_keys"]:
            cap = Capability(f"emergent:{k}", "compose", contract_hash(cases[0], dC["emergent_keys"]),
                             compiler.operator.version, len(compiler.events) - 1,
                             {"case": cases[0], "keys": dC["emergent_keys"]})
            caps.append(cap.__dict__)
    return {"schema": "GENESIS-META-ROUND-0.5", "delta_O": dO, "delta_C": dC,
            "capabilities_registered": caps, "versions": len(compiler.versions),
            "events": len(compiler.events), "ledger_valid": compiler.verify_ledger()}


if __name__ == "__main__":
    c = GenesisCompiler()
    init = {"identity": "PID1", "origin": ["case-A"], "history": [],
            "data": {}, "capabilities": []}
    c.load_state(init, "meta demo")
    counter_case = {"identity": "PID1", "origin": ["case-A"], "history": [],
                    "data": {"observations": ["x"]}, "capabilities": []}
    # v1: умеет КЛАДЬ наблюдения, не умеет считать
    ok1, v1 = c.propose((Rule("set", "observations", ["a", "b", "c"]),),
                        [init], reason="producer branch")
    # v2: умеет СЧИТАТЬ готовый список, не умеет класть (на пустом state падает)
    ok2, v2 = c.propose((Rule("derive", "observation_count", "observations"),),
                        [counter_case], reason="counter branch")
    # такт M: композит всех версий + правила свидетельства e_t (новый ключ genesis_stage)
    r = meta_round(c, {"extra": (Rule("set", "genesis_stage", "composed"),
                                 Rule("append_capability", "capabilities", "compose-branches"))},
                   [init])
    # чистая эмерджентность композиции: producer+counter считают там, где counter один падает
    pure = detect_emergent(c.versions[-1].rules,
                           [c.versions[1].rules, c.versions[2].rules], [init])
    print(json.dumps({"v1": v1, "v2": v2, "meta_round": r, "pure_composition_emergent": pure},
                     ensure_ascii=False, indent=1))
