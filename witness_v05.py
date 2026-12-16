#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.5 — независимый свидетель W.

Закрывает пункт 6 плана Operator Genesis: «независимая проверка новизны и корректности»
и формулу W: (e_t, S_{t+1}, ΔO_t, ΔC_t, Π_{t+1}) -> V_t с шестью вердиктами:
  CONFIRMED / PARTIAL / REFUTED / UNKNOWN / NOT_CHECKED / INVALID.

Принцип: свидетель НЕ участвует в генерации и НЕ верит генератору. Он
  - пересчитывает журнал по хэш-цепи (не вызывает verify_ledger — своя реализация);
  - перепроигрывает контрольные случаи родителям и ребёнку (своё исполнение правил);
  - пересчитывает итерацию неподвижной точки по сохранённой траектории (свои шаги);
  - проверяет сверку по провенансу (хэш журнала ветви).
Вердикт может быть отрицательным для собственного же роя — это штатная работа.

stdlib only.
"""
from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine_v0_2 import canonical, digest  # noqa: E402

def witness_reach_static(rules: tuple, case: dict) -> list | None:
    """Независимый интерпретатор W: не импортирует и не вызывает код M/engine."""
    if not isinstance(case, dict) or not isinstance(case.get("data", {}), dict):
        return None
    state = deepcopy(case)
    state.setdefault("data", {})
    state.setdefault("capabilities", [])
    if not isinstance(state["capabilities"], list):
        return None
    for rule in rules:
        op = getattr(rule, "op", None)
        key = getattr(rule, "key", None)
        value = getattr(rule, "value", None)
        if not isinstance(key, str) or key in {"identity", "origin", "history"}:
            return None
        if op == "set":
            state["data"][key] = deepcopy(value)
        elif op == "append_capability":
            if key != "capabilities":
                return None
            if value not in state["capabilities"]:
                state["capabilities"].append(deepcopy(value))
        elif op == "derive":
            source = state["data"].get(str(value))
            if not isinstance(source, list):
                return None
            state["data"][key] = len(source)
        else:
            return None
    return sorted(state["data"].keys())


CONFIRMED, PARTIAL, REFUTED, UNKNOWN, NOT_CHECKED, INVALID = (
    "CONFIRMED", "PARTIAL", "REFUTED", "UNKNOWN", "NOT_CHECKED", "INVALID")


def verify_ledger_independent(events: list) -> bool:
    """Своя реализация сверки хэш-цепи (не engine_v0_2.verify_ledger)."""
    prev = None
    for e in events:
        body = {"seq": e.seq, "kind": e.kind, "before_hash": e.before_hash,
                "after_hash": e.after_hash, "operator_hash": e.operator_hash,
                "payload": e.payload, "previous_event_hash": prev}
        if e.previous_event_hash != prev or digest(body) != e.event_hash:
            return False
        prev = e.event_hash
    return True


class WitnessV05:
    """W: (e_t, S_{t+1}, ΔO_t, ΔC_t, Π_{t+1}) -> V_t."""

    def __init__(self, name: str = "witness-v05"):
        self.name = name

    # ---- новизна: эмерджентная способность действительно эмерджентна?
    def verify_novelty(self, claim: dict, child_rules: tuple, parent_rules_list: list,
                       cases: list) -> dict:
        """claim: {emergent_keys: [...], born_from_version: int}. Свидетель сам исполняет
        правила: ключи, достижимые ребёнком, и union ключей родителей. Подделка новизны
        (ключ уже есть у родителя) => REFUTED. Ребёнок не достигает ключа => INVALID."""
        child_keys: set = set()
        for case in cases:
            r = witness_reach_static(child_rules, case)
            if r:
                child_keys |= set(r)
        parent_keys: set = set()
        for pr in parent_rules_list:
            for case in cases:
                r = witness_reach_static(pr, case)
                if r:
                    parent_keys |= set(r)
        claimed = set(claim.get("emergent_keys", []))
        truly = child_keys - parent_keys
        if claimed and not claimed.issubset(child_keys):
            return {"verdict": INVALID,
                    "why": "ребёнок не может достичь заявленного ключа ни на одном контрольном случае",
                    "claimed": sorted(claimed), "child_keys": sorted(child_keys)}
        if not claimed.issubset(truly):
            return {"verdict": REFUTED,
                    "why": "заявленная новизна уже достижима родителем",
                    "claimed": sorted(claimed), "truly_emergent": sorted(truly)}
        if not claimed:
            return {"verdict": NOT_CHECKED, "why": "пустая заявка на новизну",
                    "truly_emergent": sorted(truly)}
        return {"verdict": CONFIRMED, "claimed": sorted(claimed),
                "truly_emergent": sorted(truly),
                "method": "свидетель переиграл контрольные случаи родителям и ребёнку независимо"}

    # ---- журнал: корректен ли у компилятора?
    def verify_compiler(self, compiler) -> dict:
        ok = verify_ledger_independent(compiler.events)
        return {"verdict": CONFIRMED if ok else INVALID,
                "events": len(compiler.events), "method": "независимый пересчёт хэш-цепи"}

    # ---- неподвижная точка: траектория честна?
    def verify_fixed_point(self, run_json: dict) -> dict:
        """Пересчитывает заявленную стабилизацию (вход — вывод iterate_fixed_point):
        после stabilized_at все d_q обязаны быть 0, а журнал — строго расти шаг за шагом."""
        steps = run_json["steps"]
        s_at = run_json.get("stabilized_at")
        if s_at is None:
            return {"verdict": UNKNOWN, "why": "стабилизация не заявлена"}
        tail = [s for s in steps if s.get("step", 0) > s_at and "d_q" in s]
        stable = all(s["d_q"] == 0.0 for s in tail)
        hl = [s["history_len"] for s in steps if "history_len" in s]
        growing = all(b > a for a, b in zip(hl, hl[1:])) and len(hl) >= 2
        if not stable:
            return {"verdict": REFUTED, "why": "после заявленной стабилизации найден ненулевой d_q",
                    "tail": tail}
        if not growing:
            return {"verdict": INVALID, "why": "журнал не растёт строго — траектория подменена",
                    "history_len": hl}
        return {"verdict": CONFIRMED, "stabilized_at": s_at, "tail_zero_steps": len(tail),
                "history_strictly_growing": True}

    # ---- сведение: происхождение сохранено?
    def verify_reconciliation(self, merged: dict, carrier: dict, account: dict,
                              provenance: dict) -> dict:
        from reconcile import verify_reconciliation
        r = verify_reconciliation(merged, carrier, account, provenance)
        verdict = CONFIRMED if r["all_pass"] else INVALID
        return {"verdict": verdict, "checks": r}

    # ---- сводный вердикт одного такта 𝔊
    def witness_round(self, compiler, delta_O: dict, delta_C: dict, cases: list,
                      claim: dict | None = None) -> dict:
        e = {"ledger": self.verify_compiler(compiler)}
        if delta_O.get("accepted") and child_rules_is_available(delta_O, compiler):
            child = compiler.versions[-1].rules
            parents = [compiler.versions[i].rules for i in range(len(compiler.versions) - 1)]
            if claim is None:
                from meta_operator import detect_emergent
                dC = detect_emergent(child, parents, cases)
                claim = {"emergent_keys": dC["emergent_keys"]}
            e["novelty"] = self.verify_novelty(claim, child, parents, cases)
        verdicts = [v["verdict"] for v in e.values() if isinstance(v, dict) and "verdict" in v]
        if INVALID in verdicts or REFUTED in verdicts:
            overall = INVALID if INVALID in verdicts else REFUTED
        elif PARTIAL in verdicts:
            overall = PARTIAL
        elif verdicts and all(v == CONFIRMED for v in verdicts):
            overall = CONFIRMED
        else:
            overall = UNKNOWN
        return {"schema": "GENESIS-WITNESS-0.5", "witness": self.name,
                "evidence": e, "overall": overall}


def child_rules_is_available(delta_O: dict, compiler) -> bool:
    return delta_O.get("versions_after", 0) > delta_O.get("versions_before", 0)


if __name__ == "__main__":
    # демо: свидетель ловит подделку новизны. Контрольный случай с ПУСТЫМИ данными:
    # счётчик-родитель один падает (нет списка), композит же сначала кладёт список.
    child = (  # композит: кладёт наблюдения И считает
        __import__("engine_v0_2").Rule("set", "observations", ["a", "b", "c"]),
        __import__("engine_v0_2").Rule("derive", "observation_count", "observations"),
    )
    parent_producer = (child[0],)
    parent_counter = (child[1],)
    cases = [{"identity": "PID1", "origin": ["c"], "history": [],
              "data": {}, "capabilities": []}]
    w = WitnessV05()
    honest = w.verify_novelty({"emergent_keys": ["observation_count"]}, child,
                              [parent_producer, parent_counter], cases)
    fake = w.verify_novelty({"emergent_keys": ["observations"]}, child,
                            [parent_producer, parent_counter], cases)
    print(json.dumps({"honest": honest, "fake": fake}, ensure_ascii=False, indent=1))
