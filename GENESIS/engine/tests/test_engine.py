# -*- coding: utf-8 -*-
"""Тесты GENESIS ENGINE — приёмка QA (#179).

Покрывают все 10 механизмов: онтология, зависимости, планирование,
оркестрация, маршрутизация агентов, артефакты, машина состояний,
ворота, восстановление, знания.

Запуск из каталога GENESIS/engine:  python3 -m pytest tests/ -v
"""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ENGINE_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ENGINE_ROOT))

from genesis_engine import (                     # noqa: E402
    Registry, DependencyEngine, StateMachine, IllegalTransition,
    Planner, PROFILES, GateEngine, Orchestrator,
    STATES, TRANSITIONS,
)


@pytest.fixture(scope="module")
def reg() -> Registry:
    return Registry()


@pytest.fixture(scope="module")
def deps(reg) -> DependencyEngine:
    return DependencyEngine(reg)


@pytest.fixture(scope="module")
def orch() -> Orchestrator:
    return Orchestrator("AI-2D-SERIES")


# ---------------------------------------------------------------- 1. онтология
def test_registry_loads_1585(reg):
    assert len(reg.ops) == 1585, f"ожидалось 1585 операций, получено {len(reg.ops)}"
    assert len(reg.catalog_gates) == 16
    assert len(reg.stages) == 71
    stats = reg.stats()
    assert stats["cross_ops"] == 25  # 1561–1585 сквозные процессы


def test_every_operation_has_contract_fields(reg):
    for op in reg.ops.values():
        assert op.op_text, f"{op.id}: пуст op_text"
        assert op.agent_role, f"{op.id}: пуст agent_role"
        assert op.fallback, f"{op.id}: пуст fallback (нет политики отката)"
        assert op.steps, f"{op.id}: нет шагов"
        assert op.outputs, f"{op.id}: нет выходных артефактов"


def test_no_duplicate_numbers(reg):
    nos = [op.global_no for op in reg.ops.values()]
    assert len(nos) == len(set(nos)) == 1585


# ---------------------------------------------------------------- 2. зависимости
def test_topological_order_full_no_cycles(deps, reg):
    order = deps.topological_order()
    assert len(order) == len(reg.ops)
    pos = {oid: i for i, oid in enumerate(order)}
    for op in reg.ops.values():
        for dep in deps.deps_of(op.id):
            assert pos[dep] < pos[op.id], f"нарушен порядок: {dep} должен идти раньше {op.id}"


def test_readiness_requires_deps_approved(deps, reg):
    op_id = next(oid for oid in deps.topological_order() if deps.deps_of(oid))
    dep_id = deps.deps_of(op_id)[0]
    reg.get(dep_id).status = "IN_PROGRESS"
    assert not deps.is_ready(op_id)
    reg.get(dep_id).status = "APPROVED"
    assert deps.is_ready(op_id)
    reg.get(dep_id).status = "NOT_STARTED"


def test_descendants_cascade(deps):
    order = deps.topological_order()
    first_with_desc = next(oid for oid in order if deps.deps_of(oid))
    desc = deps.descendants_of(first_with_desc)
    assert len(desc) > 0


# ---------------------------------------------------------------- 3. машина состояний
def test_state_machine_legal_path(reg):
    sm = StateMachine(reg)
    op_id = next(oid for oid in reg.ops if reg.get(oid).status == "NOT_STARTED" and not reg.get(oid).is_human_gate)
    oid = next(oid for oid in reg.ops if reg.get(oid).family != "APPROVE")
    sm.transition(oid, "IN_PROGRESS", actor="test", reason="t")
    sm.transition(oid, "REVIEW", actor="test", reason="t")
    sm.transition(oid, "APPROVED", actor="test", reason="t")
    sm.transition(oid, "LOCKED", actor="test", reason="t")
    assert reg.get(oid).status == "LOCKED"


def test_state_machine_rejects_skip(reg):
    sm = StateMachine(reg)
    oid = next(oid for oid in reg.ops if reg.get(oid).status == "NOT_STARTED")
    with pytest.raises(IllegalTransition):
        sm.transition(oid, "APPROVED", actor="test")   # NOT_STARTED → APPROVED запрещено


def test_human_gate_never_signed_by_machine(reg):
    sm = StateMachine(reg)
    oid = next(oid for oid in reg.ops if reg.get(oid).is_human_gate)
    with pytest.raises(IllegalTransition):
        sm.transition(oid, "APPROVED", actor="машина")
    with pytest.raises(IllegalTransition):
        sm.transition(oid, "LOCKED", actor="машина")


def test_all_states_have_transitions():
    for s in STATES:
        assert s in TRANSITIONS, f"состояние {s} без таблицы переходов"


# ---------------------------------------------------------------- 4. планировщик
def test_profiles_exclude_stages():
    assert PROFILES["AI-2D-SERIES"]["excluded_stages"] == [19, 20, 21, 23, 65, 66]
    # AI-3D-FILM отключает только традиционные технологии, 3D-конвейер полный
    assert PROFILES["AI-3D-FILM"]["excluded_stages"] == [65, 66]
    assert 19 not in PROFILES["AI-3D-FILM"]["excluded_stages"]


def test_plan_rows_cover_active_stages(orch):
    rows = orch.planner.plan_rows()
    active = [r for r in rows if r.active]
    assert len(active) == 71 - 6
    assert all(not r.active for r in rows if r.stage in {19, 20, 21, 23, 65, 66})


def test_queue_executable_only_ready(orch):
    orch.tick()
    q = orch.state["queue"]
    for ref in q["next"] + q["human_gates"]:
        b = next(bb for bb in orch.state["briefs"] + orch.state["human_gate_briefs"] if bb["id"] == ref["id"])
        assert b["ready"], f"{b['id']} в очереди, но зависимости не удовлетворены"


def test_queue_routes_to_wp_issues(orch):
    orch.tick()
    for ref in orch.state["queue"]["next"]:
        assert ref["issue"].startswith("#"), f"{ref['id']}: нет issue маршрута"


# ---------------------------------------------------------------- 5. ворота
def test_catalog_gate_status_shape(orch):
    st = orch.gates.catalog_gate_status("G01")
    assert st["id"] == "G01" and "verdict" in st and "blocking" in st


def test_pipeline_evidence_check_missing_file(orch):
    c = orch.gates.evidence_check("__нет_такого_файла__.md")
    assert c["exists"] is False and c["ok"] is False


def test_pipeline_evidence_check_real_file(orch):
    c = orch.gates.evidence_check("DECISIONS_LOG.md")
    assert c["exists"] and c["bytes"] > 0 and c["ok"]


def test_pipeline_verify_products_honest(orch):
    rep = orch.gates.verify_all()
    assert rep["products"], "конвейер не прочитан"
    for p in rep["products"]:
        assert p["proved_pass"] <= p["declared_pass"]


def test_pass_via_skipped_gate_flagged(orch):
    """Если перед PASS есть непройденное изделие-ворото — флаг нарушения."""
    rep = orch.gates.verify_all()
    for p in rep["products"]:
        seen_fail = False
        for c in p["gates"]:
            if c["declared"] in {"FAIL", "BLOCKED", "NOT_STARTED"}:
                seen_fail = True
            if c["proved"] == "PASS_VIA_SKIPPED_GATE":
                assert seen_fail


# ---------------------------------------------------------------- 6. восстановление
def test_recovery_plan_shape(orch):
    plan = orch.gates.recovery_plan("OPS-0001", "тест")
    assert plan["failed_op"] == "OPS-0001"
    assert "cascade_recheck" in plan and "fallback_policy" in plan


def test_recovery_cascade_covers_descendants(deps, orch):
    plan = orch.gates.recovery_plan("OPS-0001", "тест")
    desc = deps.descendants_of("OPS-0001")
    assert plan["cascade_recheck"] == desc


# ---------------------------------------------------------------- 7. оркестрация
def test_tick_produces_state(orch):
    orch.tick()
    s = orch.state
    assert s["schema"] == "genesis-engine-state"
    assert s["state_hash"]
    assert s["queue"]["executable_total"] + s["queue"]["human_total"] + s["queue"]["blocked_total"] > 0


def test_brief_has_contract_fields(orch):
    orch.tick()
    if not orch.state["briefs"]:
        pytest.skip("очередь пуста в этом профиле")
    b = orch.state["briefs"][0]
    for f in ("id", "no", "hier", "stage", "text", "steps", "outputs",
              "fallback", "owner_wp", "owner_issue", "exit_gate"):
        assert f in b, f"бриф без поля {f}"


def test_tick_idempotent(orch):
    orch.tick()
    h1 = orch.state["state_hash"]
    orch.tick()
    assert h1 == orch.state["state_hash"]


def test_persist_roundtrip(orch, tmp_path):
    orch.tick()
    orch.persist()
    state_file = ENGINE_ROOT / "out" / "state.json"
    data = json.loads(state_file.read_text(encoding="utf-8"))
    assert data["schema"] == "genesis-engine-state"
    manifest_file = ENGINE_ROOT / "out" / "manifest.json"
    man = json.loads(manifest_file.read_text(encoding="utf-8"))
    assert "genesis-engine-data-algorithms" in str(man["artifacts"].keys()) or man["artifacts"]


# ---------------------------------------------------------------- 8. знания
def test_knowledge_decisions_log(orch):
    orch.tick()
    k = orch.state["knowledge"]
    assert "decisions_log" in k and k.get("bytes", 0) > 0


# ---------------------------------------------------------------- 9. CLI
def test_cli_plan_runs():
    from genesis_engine.cli import main
    assert main(["plan"]) == 0


def test_cli_verify_runs():
    from genesis_engine.cli import main
    assert main(["verify"]) == 0


def test_cli_brief_by_number():
    from genesis_engine.cli import main
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = main(["brief", "27"])
    assert rc == 0 and "OPS-0027" in buf.getvalue()
