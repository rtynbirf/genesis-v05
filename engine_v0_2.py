"""GENESIS Transform Operator v0.2 — доделанные лимиты v0.1.

v0.1 умел менять собственный оператор через propose -> проверка -> новая версия, но:
  - не было НИКАКИХ границ: число правил, глубина происхождения, шаги, размер состояния/значений, длина журнала;
  - рекурсивного порождения оператора (v0.4 «Operator Genesis») не было — только ручной кандидат;
  - `demo()` подменял состояние в обход журнала (compiler.state = ...), разрывая цепочку хэшей;
  - не проверялось, что правило применимо к состоянию без KeyError (падение трактовалось как «отказ»);
  - `append_capability` принимал любой ключ.

Здесь: Budget (жёсткие лимиты), spawn (композиция версий -> кандидат), load_state (в журнале),
все отказы — записанные события OPERATOR_CHANGE_REJECTED / BUDGET_EXCEEDED, версии и история не перезаписываются.
stdlib only.
"""
from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass, asdict
from hashlib import sha256
from typing import Any

ALLOWED_OPS = {"set", "append_capability", "derive"}
PROTECTED = {"origin", "history", "identity"}


def canonical(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(obj: Any) -> str:
    return sha256(canonical(obj).encode("utf-8")).hexdigest()


class BudgetExceeded(Exception):
    """Нарушен лимит. Не ошибка программы, а штатный отказ с причиной."""


@dataclass(frozen=True)
class Budget:
    max_rules: int = 16            # правил в одном операторе
    max_versions: int = 64         # версий оператора за жизнь компилятора
    max_lineage_depth: int = 8     # длина цепочки parent_hash (глубина рекурсивного порождения)
    max_steps_per_apply: int = 64  # исполнений правил за один apply
    max_value_bytes: int = 4096    # размер значения одного правила
    max_state_bytes: int = 262144  # канонический размер состояния
    max_history: int = 1024        # записей history
    max_events: int = 4096         # событий журнала


@dataclass(frozen=True)
class Rule:
    op: str
    key: str
    value: Any = None


@dataclass(frozen=True)
class OperatorVersion:
    version: int
    rules: tuple
    parent_hash: str | None
    operator_hash: str
    depth: int


@dataclass(frozen=True)
class Event:
    seq: int
    kind: str
    before_hash: str
    after_hash: str
    operator_hash: str
    payload: dict
    previous_event_hash: str | None
    event_hash: str


class GenesisCompiler:
    def __init__(self, initial_rules: tuple = (), budget: Budget = Budget()):
        self.budget = budget
        self.versions: list[OperatorVersion] = []
        self.events: list[Event] = []
        self.state: dict = {"identity": "PID1", "origin": ["initial"], "history": [], "data": {}, "capabilities": []}
        self._check_rules(initial_rules)
        self._install(initial_rules, None, "bootstrap")

    # ---------- свойства ----------
    @property
    def operator(self) -> OperatorVersion:
        return self.versions[-1]

    # ---------- журнал ----------
    def _record(self, kind, before, after, op_hash, payload):
        if len(self.events) >= self.budget.max_events:
            raise BudgetExceeded("max_events")
        prev = self.events[-1].event_hash if self.events else None
        body = {"seq": len(self.events), "kind": kind, "before_hash": digest(before), "after_hash": digest(after),
                "operator_hash": op_hash, "payload": payload, "previous_event_hash": prev}
        self.events.append(Event(body["seq"], kind, body["before_hash"], body["after_hash"], op_hash,
                                 deepcopy(payload), prev, digest(body)))

    def verify_ledger(self) -> bool:
        prev = None
        for e in self.events:
            body = {"seq": e.seq, "kind": e.kind, "before_hash": e.before_hash, "after_hash": e.after_hash,
                    "operator_hash": e.operator_hash, "payload": e.payload, "previous_event_hash": prev}
            if e.previous_event_hash != prev or digest(body) != e.event_hash:
                return False
            prev = e.event_hash
        return True

    # ---------- границы ----------
    def _check_rules(self, rules: tuple):
        b = self.budget
        if len(rules) > b.max_rules:
            raise BudgetExceeded(f"max_rules {len(rules)}>{b.max_rules}")
        for r in rules:
            if r.op not in ALLOWED_OPS:
                raise ValueError(f"unsupported operation: {r.op}")
            if r.key in PROTECTED:
                raise ValueError(f"protected field: {r.key}")
            if r.op == "append_capability" and r.key != "capabilities":
                raise ValueError("append_capability requires key 'capabilities'")
            if len(canonical(r.value)) > b.max_value_bytes:
                raise BudgetExceeded(f"max_value_bytes for rule {r.key}")

    def _check_state(self, st: dict):
        if len(canonical(st)) > self.budget.max_state_bytes:
            raise BudgetExceeded("max_state_bytes")
        if len(st.get("history", [])) > self.budget.max_history:
            raise BudgetExceeded("max_history")

    # ---------- версии ----------
    def _install(self, rules, parent: OperatorVersion | None, reason: str):
        if len(self.versions) >= self.budget.max_versions:
            raise BudgetExceeded("max_versions")
        depth = 0 if parent is None else parent.depth + 1
        if depth > self.budget.max_lineage_depth:
            raise BudgetExceeded(f"max_lineage_depth {depth}>{self.budget.max_lineage_depth}")
        body = {"version": len(self.versions), "rules": [asdict(r) for r in rules],
                "parent_hash": parent.operator_hash if parent else None}
        v = OperatorVersion(body["version"], tuple(rules), body["parent_hash"], digest(body), depth)
        self.versions.append(v)
        self._record("OPERATOR_VERSION_CREATED", self.state, self.state, v.operator_hash,
                     {"reason": reason, "version": v.version, "depth": depth})
        return v

    # ---------- исполнение ----------
    def _exec_rule(self, state: dict, rule: Rule) -> dict:
        out = deepcopy(state)
        if rule.op == "set":
            out["data"][rule.key] = deepcopy(rule.value)
        elif rule.op == "append_capability":
            if rule.value not in out["capabilities"]:
                out["capabilities"].append(deepcopy(rule.value))
        elif rule.op == "derive":
            src = out["data"].get(str(rule.value))
            if not isinstance(src, list):
                raise TypeError(f"derive source '{rule.value}' missing or not a list")
            out["data"][rule.key] = len(src)
        return out

    def _preserved(self, before: dict, after: dict):
        if before.get("identity") != after.get("identity"):
            raise AssertionError("invariant violated: identity")
        for k in ("origin", "history"):
            old, new = before.get(k, []), after.get(k, [])
            if not isinstance(new, list) or new[:len(old)] != old:
                raise AssertionError(f"invariant violated: {k} prefix")

    def load_state(self, state: dict, reason: str = "load"):
        """Единственный легальный способ подменить состояние — через журнал."""
        for k in ("identity", "origin", "history", "data", "capabilities"):
            if k not in state:
                raise ValueError(f"state missing '{k}'")
        self._check_state(state)
        before = self.state
        self.state = deepcopy(state)
        self._record("STATE_LOADED", before, self.state, self.operator.operator_hash, {"reason": reason})

    def apply(self, record: dict) -> dict:
        before = deepcopy(self.state)
        w = deepcopy(self.state)
        w["origin"].append(record.get("source", "unspecified"))
        w["history"].append({"input": deepcopy(record), "operator_version": self.operator.version})
        steps = 0
        try:
            for r in self.operator.rules:
                steps += 1
                if steps > self.budget.max_steps_per_apply:
                    raise BudgetExceeded("max_steps_per_apply")
                w = self._exec_rule(w, r)
            self._preserved(before, w)
            self._check_state(w)
        except (BudgetExceeded, AssertionError, TypeError, ValueError) as exc:
            self._record("APPLY_REJECTED", before, before, self.operator.operator_hash, {"reason": str(exc), "input": record})
            raise
        self.state = w
        self._record("STATE_TRANSFORMED", before, w, self.operator.operator_hash,
                     {"input": record, "operator_version": self.operator.version, "steps": steps})
        return deepcopy(w)

    # ---------- изменение оператора ----------
    def propose(self, candidate: tuple, cases: list, reason: str = "validated operator mutation"):
        """Кандидат проходит: лимиты -> допустимость -> прогон на копиях контрольных состояний -> новая версия."""
        cur = self.operator
        try:
            if not cases:
                raise ValueError("no validation cases: a mutation without control states is refused")
            self._check_rules(candidate)
            for case in cases:
                probe = deepcopy(case)
                for k, d in (("data", {}), ("capabilities", [])):
                    probe.setdefault(k, d)
                for r in candidate:
                    probe = self._exec_rule(probe, r)
                self._preserved(case, probe)
                self._check_state(probe)
            v = self._install(candidate, cur, reason)
        except (BudgetExceeded, AssertionError, TypeError, ValueError) as exc:
            self._record("OPERATOR_CHANGE_REJECTED", self.state, self.state, cur.operator_hash, {"reason": str(exc)})
            return False, f"REJECTED: {exc}"
        self._record("OPERATOR_CHANGE_ACCEPTED", self.state, self.state, v.operator_hash,
                     {"from": cur.version, "to": v.version})
        return True, f"ACCEPTED: operator v{v.version}"

    def spawn(self, from_versions: list, cases: list, extra: tuple = ()):
        """Рекурсивное порождение: новый оператор = дедуплицированная композиция правил существующих версий (+extra).
        Порядок: правила версий в заданном порядке; повтор (op,key,value) отбрасывается. Лимиты те же."""
        seen, rules = set(), []
        for i in from_versions:
            if not 0 <= i < len(self.versions):
                self._record("OPERATOR_CHANGE_REJECTED", self.state, self.state, self.operator.operator_hash,
                             {"reason": f"unknown version {i}"})
                return False, f"REJECTED: unknown version {i}"
            for r in self.versions[i].rules:
                k = canonical(asdict(r))
                if k not in seen:
                    seen.add(k); rules.append(r)
        for r in extra:
            k = canonical(asdict(r))
            if k not in seen:
                seen.add(k); rules.append(r)
        return self.propose(tuple(rules), cases, reason=f"spawn from {list(from_versions)}")


def demo() -> dict:
    c = GenesisCompiler()
    init = {"identity": "PID1", "origin": ["case-A"], "history": [], "data": {"observations": ["a", "b", "c"]}, "capabilities": []}
    ok1, _ = c.propose((Rule("derive", "observation_count", "observations"), Rule("append_capability", "capabilities", "count_observations")), [init])
    ok2, _ = c.spawn([1], [init], extra=(Rule("set", "stage", "spawned"),))
    c.load_state(init, "demo-control")
    res = c.apply({"source": "synthetic-control"})
    bad, why = c.propose((Rule("set", "origin", ["erased"]),), [init])
    return {"versions": len(c.versions), "events": len(c.events), "accepted": [ok1, ok2], "applied_count": res["data"]["observation_count"],
            "stage": res["data"]["stage"], "negative_control": why, "ledger_valid": c.verify_ledger()}


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
