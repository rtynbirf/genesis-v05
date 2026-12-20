# -*- coding: utf-8 -*-
"""Тесты GENESIS ENGINE v3.0.0 — приёмка QA (#179), часть 3.

Покрывают приращения ТЗ (GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md):
  §4.1  Intent-контракт: валидация, отказ недоопределённым, ворота уточнения
  §4.4  минимально-достаточный план по замыслу (включено/пропущено/переисп.
        /заблокировано + объяснение), параллельные фронтиры
  §4.5  волны/лайны/бюджеты/лизы/ретраи/отмена/resume (durable execution)
  §4.7  реестр артефактов: неизменяемые версии, reuse по совместимости
  §4.11 предложения процесса с регрессионным доказательством до принятия
  INT#178 связка ворот изделий G0–G7 ↔ операции каталога (честная дельта)
  §7    Definition of Done: 10/10 исполняется harness'ом end-to-end

Запуск из каталога GENESIS/engine:  python3 -m pytest tests/ -q
"""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ENGINE_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ENGINE_ROOT))

from genesis_engine import (                     # noqa: E402
    Registry, DependencyEngine, StateMachine,
    Intent, intent_from_dict, validate, IntentValidationError,
    ArtifactRegistry, inputs_signature,
    IntentPlanner, Scheduler, LocalExecutor, SchedulerBudget, SchedulerInterrupted,
    LearningLoop, ProcessProposal,
    gate_binding, product_gate_alignment, GATE_FEEDING_FAMILIES,
    run_dod, Ledger,
)
from genesis_engine.dod import DEMO_INTENT       # noqa: E402
from genesis_engine.core import SATISFYING       # noqa: E402
from genesis_engine.cli import main as cli_main  # noqa: E402


@pytest.fixture(scope="module")
def reg() -> Registry:
    return Registry()


@pytest.fixture(scope="module")
def deps(reg) -> DependencyEngine:
    return DependencyEngine(reg)


def _world(tmp_path):
    r = Registry()
    led = Ledger(tmp_path / "ledger.jsonl")
    d = DependencyEngine(r)
    sm = StateMachine(r, ledger=led)
    return r, d, sm, led, ArtifactRegistry()


def _intent(tmp_path, outputs=None, **overrides) -> Intent:
    data = json.loads(json.dumps(DEMO_INTENT))
    if outputs is not None:
        data["required_outputs"] = outputs
    data.update(overrides)
    i = intent_from_dict(data)
    validate(i)
    return i


# ================================================================ §4.1 Intent
def test_intent_valid_accepted():
    i = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    rep = validate(i)
    assert rep["verdict"] == "VALID", rep
    assert i.status == "VALID"


@pytest.mark.parametrize("patch,expect", [
    ({"required_outputs": []}, "REJECTED"),
    ({"acceptance_criteria": []}, "REJECTED"),
    ({"risk_class": "EXTREME"}, "REJECTED"),
    ({"objective": "коротко"}, "REJECTED"),
    ({"intent_id": ""}, "REJECTED"),
    ({"budget": {"max_ops": -5, "max_waves": 8, "max_retries": 1, "max_parallel": 2}},
     "REJECTED"),
    ({"risk_class": "HIGH"}, "CLARIFICATION_REQUIRED"),
    ({"required_outputs": [{"artifact_type": "карточка науки"}]},
     "CLARIFICATION_REQUIRED"),
])
def test_intent_rejects_underspecified(patch, expect):
    data = json.loads(json.dumps(DEMO_INTENT))
    data.update(patch)
    rep = validate(intent_from_dict(data))
    assert rep["verdict"] == expect, rep
    if expect == "REJECTED":
        assert rep["errors"], "отказ обязан называть точные причины"


def test_intent_unknown_field_is_contract_error():
    bad = json.loads(json.dumps(DEMO_INTENT))
    bad["внезапное_поле"] = 1
    with pytest.raises(IntentValidationError):
        intent_from_dict(bad)


def test_intent_machine_checkable_needs_real_check():
    data = json.loads(json.dumps(DEMO_INTENT))
    data["acceptance_criteria"] = [{"id": "AC-1", "check": "ок",
                                    "machine_checkable": True}]
    rep = validate(intent_from_dict(data))
    assert rep["verdict"] == "CLARIFICATION_REQUIRED"


# ================================================================ §4.7 Артефакты
def test_artifact_register_idempotent_same_hash():
    arts = ArtifactRegistry()
    a1, c1 = arts.register("ART-X", "science", b"content", "u1", "OPS-0001")
    a2, c2 = arts.register("ART-X", "science", b"content", "u1", "OPS-0001")
    assert c1 and not c2
    assert a1.versioned_id == a2.versioned_id == "ART-X@v1"


def test_artifact_never_overwritten_new_version():
    arts = ArtifactRegistry()
    arts.register("ART-X", "science", b"v1-content", "u1", "OPS-0001")
    a2, created = arts.register("ART-X", "science", b"v2-content", "u1", "OPS-0001")
    assert created and a2.version == 2
    assert len(arts.history("ART-X")) == 2          # провенанс не стирается


def test_artifact_reuse_by_inputs_signature():
    arts = ArtifactRegistry()
    sig = inputs_signature({"OPS-0001": "h1"})
    arts.register("ART-X", "science", b"content", "u", "OPS-0001",
                  verification_status="PASS", evidence_links=[f"inputs:{sig}"])
    assert arts.find_reusable("ART-X", sig) is not None
    assert arts.find_reusable("ART-X", "другая-сигнатура") is None
    # непринятый артефакт не переиспользуется
    arts2 = ArtifactRegistry()
    arts2.register("ART-Y", "science", b"c", "u", "OPS-0002",
                   verification_status="NOT_RUN", evidence_links=[f"inputs:{sig}"])
    assert arts2.find_reusable("ART-Y", sig) is None


def test_artifact_lineage_records_parents():
    arts = ArtifactRegistry()
    arts.register("ART-P", "RESEARCH", b"p", "u", "OPS-0031")
    arts.register("ART-C", "QC", b"c", "u", "OPS-0030", source_inputs=["ART-P"])
    lin = arts.lineage_of("ART-C")
    assert lin["parents"]["ART-P"]["producer_task"] == "OPS-0031"


# ================================================================ §4.4 План
def test_plan_seed_selection_science(reg, deps):
    plan = IntentPlanner(reg, deps).build(_intent(None, outputs=[
        {"artifact_type": "карточка науки", "location": "out/", "schema": "science card"}]))
    assert plan.executable_ops == ["OPS-0031"]
    assert not plan.unmatched_outputs


def test_plan_story_chain_three_ops(reg, deps):
    plan = IntentPlanner(reg, deps).build(_intent(None, outputs=[
        {"artifact_type": "сценарий серии", "location": "out/", "schema": "screenplay"}]))
    assert plan.executable_ops == ["OPS-0051", "OPS-0052", "OPS-0053"]
    assert len(plan.waves) == 3                      # цепь → 3 волны
    assert plan.waves[0] == ["OPS-0051"]


def test_plan_reuse_compresses_plan(reg, deps, tmp_path):
    i = _intent(tmp_path, outputs=[
        {"artifact_type": "сценарий серии", "location": "out/", "schema": "screenplay"}])
    p1 = IntentPlanner(reg, deps).build(i)
    target = p1.executable_ops[0]
    sig = inputs_signature({d: "none" for d in deps.deps_of(target)[:3]})
    arts = ArtifactRegistry()
    art, _ = arts.register(f"ART-{target}", reg.get(target).family, b"x", "u",
                           target, verification_status="PASS",
                           evidence_links=[f"inputs:{sig}"])
    p2 = IntentPlanner(reg, deps).build(i, reuse_index={target: art})
    assert target in p2.by_decision("REUSED")
    assert len(p2.executable_ops) == len(p1.executable_ops) - 1


def test_plan_capability_gap_not_invented(reg, deps):
    plan = IntentPlanner(reg, deps).build(_intent(None, outputs=[
        {"artifact_type": "квантовый гравитационный двигатель", "location": "out/"}]))
    assert plan.unmatched_outputs, "нет операции — обязан быть честный CAPABILITY_GAP"
    assert "CAPABILITY_GAP" in plan.to_dict()["totals"] and \
        plan.to_dict()["totals"]["CAPABILITY_GAP"] == 1


def test_plan_profile_exclusion_skips_seed_stage(reg, deps):
    st = reg.get("OPS-0031").stage
    plan = IntentPlanner(reg, deps, excluded_stages={st}).build(_intent(None, outputs=[
        {"artifact_type": "карточка науки", "location": "out/", "schema": "science card"}]))
    assert plan.by_decision("SKIPPED_PROFILE") == ["OPS-0031"]
    assert plan.executable_ops == []


def test_plan_waves_respect_dependencies(reg, deps, tmp_path):
    plan = IntentPlanner(reg, deps).build(_intent(tmp_path))
    flat = [o for w in plan.waves for o in w]
    assert len(flat) == len(plan.executable_ops) == len(set(flat))
    covered: set = set()
    for wave in plan.waves:
        for oid in wave:
            for d in deps.deps_of(oid):
                assert d in covered or plan.nodes[d].decision == "REUSED" \
                    or reg.get(d).status in SATISFYING
        covered.update(wave)


def test_plan_human_gate_never_executed_by_machine(reg, deps, tmp_path):
    """APPROVE-операции в замыкании не исполняются машиной."""
    data = json.loads(json.dumps(DEMO_INTENT))
    data["required_outputs"] = [
        {"artifact_type": "карточка безопасности", "location": "out/",
         "schema": "safety card"}]
    i = intent_from_dict(data)
    validate(i)
    plan = IntentPlanner(reg, deps).build(i)
    for oid in plan.by_decision("BLOCKED_HUMAN"):
        assert reg.get(oid).is_human_gate


def test_plan_explain_mentions_totals(reg, deps, tmp_path):
    plan = IntentPlanner(reg, deps).build(_intent(tmp_path))
    text = plan.explain()
    assert "включено" in text and "Волн (параллельных фронтиров)" in text


# ================================================================ §4.5 Планировщик
def _scheduler(tmp_path, world=None, **ex_kw):
    r, d, sm, led, arts = world or _world(tmp_path)
    ex = LocalExecutor(tmp_path / "run", arts, led, **ex_kw)
    return r, d, sm, led, arts, Scheduler(r, d, sm, led, arts, ex)


def test_scheduler_runs_full_plan(tmp_path):
    i = _intent(tmp_path)
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    ex = LocalExecutor(tmp_path / "run", arts, led)
    sch = Scheduler(r, d, sm, led, arts, ex, budget=SchedulerBudget.from_intent(i))
    rep = sch.run(plan, "t-full")
    assert len(rep["executed"]) == len(plan.executable_ops)
    assert not rep["blocked"] and not rep["retries"]
    for oid in rep["executed"]:
        assert r.get(oid).status == "APPROVED"
        kinds = {e["payload"]["to"] for e in led.transitions_of(oid)}
        assert {"IN_PROGRESS", "REVIEW", "APPROVED"} <= kinds


def test_scheduler_lanes_respect_max_parallel(tmp_path):
    i = _intent(tmp_path)
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    ex = LocalExecutor(tmp_path / "run", arts, led)
    sch = Scheduler(r, d, sm, led, arts, ex, budget=SchedulerBudget(max_ops=48,
                    max_waves=16, max_retries=2, max_parallel=1))
    rep = sch.run(plan, "t-parallel1")
    for e in led.of_type("wave_executed"):
        assert e["payload"]["lanes"] <= 1


def test_scheduler_budget_stops_honestly(tmp_path):
    i = _intent(tmp_path)
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    ex = LocalExecutor(tmp_path / "run", arts, led)
    sch = Scheduler(r, d, sm, led, arts, ex,
                    budget=SchedulerBudget(max_ops=2, max_waves=16,
                                           max_retries=0, max_parallel=2))
    rep = sch.run(plan, "t-budget")
    assert rep["budget"]["used_ops"] <= 2
    assert any(e["type"] == "budget_exhausted" for e in led.events)


def test_scheduler_seeded_failure_blocks_descendants(tmp_path):
    i = _intent(tmp_path)
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    story = next(o for o in plan.executable_ops if r.get(o).family == "STORY")
    root = d.deps_of(story)[0]
    ex = LocalExecutor(tmp_path / "run", arts, led, fail_ops={root}, fail_attempts=99)
    sch = Scheduler(r, d, sm, led, arts, ex,
                    budget=SchedulerBudget(max_ops=48, max_waves=16,
                                           max_retries=1, max_parallel=3))
    rep = sch.run(plan, "t-seed")
    assert r.get(root).status == "NEEDS_REVISION"     # не маскируется как успех
    assert r.get(story).status == "BLOCKED"
    assert story not in rep["executed"]
    science = next(o for o in plan.executable_ops
                   if r.get(o).family in {"RESEARCH", "DATA"})
    assert r.get(science).status == "APPROVED"        # независимая работа сохранена


def test_scheduler_evidence_gate_blocks_claim_without_proof(tmp_path):
    i = _intent(tmp_path, outputs=[
        {"artifact_type": "карточка науки", "location": "out/",
         "schema": "science card"}])
    i.budget["max_retries"] = 1
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    target = plan.executable_ops[0]
    ex = LocalExecutor(tmp_path / "run", arts, led, omit_evidence_ops={target})
    sch = Scheduler(r, d, sm, led, arts, ex, budget=SchedulerBudget.from_intent(i))
    sch.run(plan, "t-gate")
    assert r.get(target).status != "APPROVED"
    reasons = [e["payload"].get("reason", "") for e in led.of_type("op_executed")
               if e["payload"]["op"] == target]
    assert any("доказательство отсутствует" in x for x in reasons)


def test_scheduler_resume_without_duplicates(tmp_path):
    i = _intent(tmp_path, outputs=[
        {"artifact_type": "сценарий серии", "location": "out/",
         "schema": "screenplay"}])
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    seed = plan.executable_ops[-1]

    def sched(crash):
        ex = LocalExecutor(tmp_path / "run", arts, led, crash_ops=crash)
        return Scheduler(r, d, sm, led, arts, ex,
                         budget=SchedulerBudget(max_ops=24, max_waves=12,
                                                max_retries=2, max_parallel=2))
    with pytest.raises(SchedulerInterrupted):
        sched(set()).run(plan, "t-resume", abort_after_ops=1)
    sched({seed}).run(plan, "t-resume")
    sched(set()).run(plan, "t-resume")
    for oid in plan.executable_ops:
        assert r.get(oid).status == "APPROVED"
        ok_events = [e for e in led.of_type("op_executed")
                     if e["payload"]["op"] == oid and e["payload"]["ok"]]
        assert len(ok_events) == 1, f"{oid}: дубликат неисключаемого действия"


def test_scheduler_cancel_ops(tmp_path):
    i = _intent(tmp_path, outputs=[
        {"artifact_type": "карточка науки", "location": "out/",
         "schema": "science card"}])
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    target = plan.executable_ops[0]
    ex = LocalExecutor(tmp_path / "run", arts, led)
    sch = Scheduler(r, d, sm, led, arts, ex, cancel_ops={target})
    rep = sch.run(plan, "t-cancel")
    assert rep["cancelled"] == [target]
    assert target not in rep["executed"]
    assert any(e["type"] == "cancelled" for e in led.events)


def test_scheduler_records_reuse_event(tmp_path):
    i = _intent(tmp_path, outputs=[
        {"artifact_type": "сценарий серии", "location": "out/",
         "schema": "screenplay"}])
    r, d, sm, led, arts = _world(tmp_path)
    plan = IntentPlanner(r, d).build(i)
    target = plan.executable_ops[0]
    sig = inputs_signature({dd: "none" for dd in d.deps_of(target)[:3]})
    arts.register(f"ART-{target}", r.get(target).family, b"x", "u", target,
                  verification_status="PASS", evidence_links=[f"inputs:{sig}"])
    plan2 = IntentPlanner(r, d).build(i, reuse_index={target: arts.latest(f"ART-{target}")})
    ex = LocalExecutor(tmp_path / "run", arts, led)
    sch = Scheduler(r, d, sm, led, arts, ex)
    sch.run(plan2, "t-reuse")
    assert any(e["type"] == "artifact_reused" for e in led.events)
    assert target not in [e["payload"]["op"] for e in led.of_type("op_executed")]


# ================================================================ §4.11 Обучение
def _evaluator(inputs: dict, rule: str) -> str:
    a, b = inputs["a"], inputs["b"]
    return ("a" if a <= b else "b") if rule == "prefer_smaller" else "a"


def _cases():
    return [{"case_id": "C1", "inputs": {"a": 5, "b": 3}, "expected": "b"},
            {"case_id": "C2", "inputs": {"a": 2, "b": 9}, "expected": "a"},
            {"case_id": "C3", "inputs": {"a": 7, "b": 7}, "expected": "a"}]


def test_learning_adopts_only_after_regression(tmp_path):
    loop = LearningLoop(Ledger(tmp_path / "l.jsonl"))
    p = ProcessProposal("PP-1", "выбор альтернативы", "alternative_rule",
                        "prefer_first", "prefer_smaller",
                        evidence=["run-1"], regression_cases=_cases(),
                        rollback="вернуть prefer_first")
    loop.propose(p)
    v = loop.prove(p, _evaluator)
    assert v["adoptable"] and v["regressions"] == []
    loop.adopt(p)
    assert p.status == "ADOPTED"
    assert loop.effective_param("alternative_rule", "prefer_first") == "prefer_smaller"


def test_learning_rejects_regression(tmp_path):
    loop = LearningLoop(Ledger(tmp_path / "l.jsonl"))
    p = ProcessProposal("PP-2", "выбор альтернативы", "alternative_rule",
                        "prefer_smaller", "prefer_first",
                        evidence=["x"], regression_cases=_cases(),
                        rollback="вернуть prefer_smaller")
    loop.propose(p)
    v = loop.prove(p, _evaluator)
    assert not v["adoptable"] and v["regressions"] == ["C1"]
    loop.reject(p, "регрессия на C1")
    assert p.status == "REJECTED"


def test_learning_adopt_without_proof_forbidden(tmp_path):
    loop = LearningLoop(Ledger(tmp_path / "l.jsonl"))
    p = ProcessProposal("PP-3", "x", "alternative_rule", "a", "b",
                        evidence=[], regression_cases=_cases(), rollback="r")
    loop.propose(p)
    with pytest.raises(ValueError):
        loop.adopt(p)


def test_learning_requires_regression_and_rollback(tmp_path):
    loop = LearningLoop(Ledger(tmp_path / "l.jsonl"))
    with pytest.raises(ValueError):
        loop.propose(ProcessProposal("PP-4", "x", "p", "a", "b",
                                     evidence=[], regression_cases=[],
                                     rollback="r"))
    with pytest.raises(ValueError):
        loop.propose(ProcessProposal("PP-5", "x", "p", "a", "b",
                                     evidence=[], regression_cases=_cases(),
                                     rollback=""))


# ================================================================ INT#178 связка
def test_gate_binding_covers_all_gates(reg):
    b = gate_binding(reg)
    assert set(b) == {"G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7"}
    for g, rec in b.items():
        assert rec["feeding_ops"] > 0, f"{g}: связка пуста"
        assert 0.0 <= rec["readiness"] <= 1.0


def test_gate_binding_g4_is_audio(reg):
    assert GATE_FEEDING_FAMILIES["G4"] == ("AUDIO",)
    b = gate_binding(reg)
    ids = set()
    from genesis_engine.gateops import feeding_ops
    ids = set(feeding_ops(reg, "G4"))
    assert ids and all(reg.get(o).family == "AUDIO" for o in ids)


def test_gate_alignment_reports_honest_delta(reg):
    rep = product_gate_alignment(reg)
    assert rep["products"], "конвейер изделий не найден"
    ep1 = next(p for p in rep["products"] if p["product"] == "apo-chemu-001")
    g7 = next(g for g in ep1["gates"] if g["gate"] == "G7")
    assert g7["declared"] == "PASS"
    assert g7["alignment"] in {"OK", "DOMAIN_ADAPTER_DELTA"}


# ================================================================ §7 DoD end-to-end
def test_dod_harness_all_ten_pass():
    rep = run_dod()
    assert rep["all_pass"], json.dumps(
        [c for c in rep["checks"] if c["verdict"] != "PASS"],
        ensure_ascii=False)[:800]
    assert rep["passed"] == 10 and rep["total"] == 10


def test_dod_report_persisted():
    from genesis_engine.dod import REPORT_PATH
    rep = run_dod()
    data = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "genesis-dod-report" and rep["all_pass"]


# ================================================================ CLI v3
def test_cli_intent_accepts_valid(tmp_path):
    f = tmp_path / "intent.json"
    f.write_text(json.dumps(DEMO_INTENT, ensure_ascii=False), encoding="utf-8")
    assert cli_main(["intent", str(f)]) == 0


def test_cli_intent_rejects_invalid(tmp_path, capsys):
    data = json.loads(json.dumps(DEMO_INTENT))
    data["required_outputs"] = []
    f = tmp_path / "bad.json"
    f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    assert cli_main(["intent", str(f)]) == 1
    assert "REJECTED" in capsys.readouterr().out


def test_cli_plan_intent_prints_explanation(tmp_path, capsys):
    f = tmp_path / "intent.json"
    f.write_text(json.dumps(DEMO_INTENT, ensure_ascii=False), encoding="utf-8")
    code = cli_main(["plan-intent", str(f)])
    assert code == 0
    out = capsys.readouterr().out
    assert "ПЛАН по замыслу" in out and "волна" in out


def test_cli_dod_exit_zero():
    assert cli_main(["dod"]) == 0
