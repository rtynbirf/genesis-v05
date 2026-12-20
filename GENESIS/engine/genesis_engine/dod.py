# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — harness Definition of Done (ТЗ §7, M8).

Механизм из ТЗ GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md §7:

  A demo is not enough. The engine is minimally demonstrated when: (10 пунктов)
  … The full run can be reproduced from its manifest.

Каждый пункт исполняется КАК КОД на живом реестре (свежий мир на каждый
пункт, изолированный журнал — производственный out/ledger.jsonl не
загрязняется, доказательства сохраняются в out/dod/check-XX/).

Вердикты честные: любой FAIL виден в отчёте; ничего не маскируется.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil

from .core import Registry, DependencyEngine, StateMachine, ENGINE_ROOT
from .artifacts import ArtifactRegistry, inputs_signature
from .intents import Intent, intent_from_dict, validate, IntentValidationError
from .planning import IntentPlanner, Plan
from .scheduler import Scheduler, LocalExecutor, SchedulerInterrupted, SchedulerBudget
from .learning import LearningLoop, ProcessProposal
from .gateops import gate_binding, product_gate_alignment
from .events import Ledger
from .gates import GateEngine

DOD_DIR = ENGINE_ROOT / "out" / "dod"
REPORT_PATH = ENGINE_ROOT / "out" / "dod_report.json"
ENGINE_VERSION = "3.0.0"

# ---------------------------------------------------------------- демо-замысел
# Наука — вершина без резолвимых зависимостей; сценарий — цепь 0051←0052←0053.
# Демо остаётся малым и детерминированным; человеческие ворота в цепи
# «безопасности» (OPS-0029 APPROVE) — материал отдельных проверок, не демо-пути.
DEMO_INTENT: dict = {
    "intent_id": "dod-ep-science-script",
    "objective": "Произвести карточку науки и сценарий серии",
    "context": "proving workload «А ПОЧЕМУ?»: фаза подготовки серии",
    "required_outputs": [
        {"artifact_type": "карточка науки", "location": "out/dod/", "schema": "science card"},
        {"artifact_type": "сценарий серии", "location": "out/dod/", "schema": "screenplay"},
    ],
    "acceptance_criteria": [
        {"id": "AC-1", "check": "карточка науки существует и непуста",
         "machine_checkable": True},
        {"id": "AC-3", "check": "сценарий существует и непуст",
         "machine_checkable": True},
    ],
    "constraints": {"hard": ["must-not-say соблюдён", "человеческие ворота не подписываются машиной"],
                    "soft": ["переиспользовать принятые артефакты, где совместимы"]},
    "risk_class": "LOW",
    "required_human_approvals": [],
    "budget": {"max_ops": 48, "max_waves": 16, "max_retries": 2, "max_parallel": 3},
    "provenance_requirements": ["sha256 артефактов в реестре", "события в журнале"],
}


def _world(check_dir: pathlib.Path):
    """Свежий мир пункта: чистый реестр + собственный журнал (DI)."""
    reg = Registry()
    ledger = Ledger(check_dir / "ledger.jsonl")
    deps = DependencyEngine(reg)
    sm = StateMachine(reg, ledger=ledger)
    arts = ArtifactRegistry()
    return reg, deps, sm, ledger, arts


def _planner(reg, deps) -> IntentPlanner:
    return IntentPlanner(reg, deps, profile="AI-2D-SERIES")


def _check(name: str, verdict: str, evidence: dict) -> dict:
    return {"check": name, "verdict": verdict, "evidence": evidence}


# ================================================================ DoD-1
def dod1_intents(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    ok, ev = True, {}
    # валидный замысел принимается
    intent = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    v = validate(intent)
    ledger.append("intent_validated", {"intent_id": intent.intent_id,
                                       "verdict": v["verdict"]},
                  actor="dod", reason="DoD-1: валидный замысел")
    ok &= v["verdict"] == "VALID"
    ev["valid_verdict"] = v["verdict"]
    # недоопределённые/нелегальные отвергаются с точными причинами
    rejects = {}
    for name, patch, expect in [
        ("no_outputs", {"required_outputs": []}, "REJECTED"),
        ("no_criteria", {"acceptance_criteria": []}, "REJECTED"),
        ("bad_risk", {"risk_class": "EXTREME"}, "REJECTED"),
        ("high_risk_no_approver", {"risk_class": "HIGH",
                                   "required_human_approvals": []},
         "CLARIFICATION_REQUIRED"),
        ("no_location", {"required_outputs": [{"artifact_type": "карточка науки"}]},
         "CLARIFICATION_REQUIRED"),
    ]:
        data = json.loads(json.dumps(DEMO_INTENT))
        data.update(patch)
        i2 = intent_from_dict(data)
        r = validate(i2)
        rejects[name] = r["verdict"]
        ledger.append("intent_validated", {"intent_id": data["intent_id"],
                                           "verdict": r["verdict"], "case": name},
                      actor="dod", reason=f"DoD-1: случай {name}")
        ok &= r["verdict"] == expect
    # неизвестное поле контракта = ошибка схемы (честный контракт)
    try:
        bad = dict(json.loads(json.dumps(DEMO_INTENT)))
        bad["суеverинное_поле"] = 1
        intent_from_dict(bad)
        ok = False
        rejects["unknown_field"] = "ПРОПУЩЕНО"
    except IntentValidationError:
        rejects["unknown_field"] = "IntentValidationError"
    ev.update(rejects=rejects, valid=ev.get("valid_verdict"))
    return _check("DoD-1 intent: валидный принят, недоопределённый отвергнут "
                  "с причинами; неоднозначность → ворота уточнения",
                  "PASS" if ok else "FAIL", ev)


# ================================================================ DoD-2
def dod2_dag(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    intent = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    ledger.append("plan_built", {"intent_id": intent.intent_id,
                                 "waves": len(plan.waves),
                                 "exec": len(plan.executable_ops)},
                  actor="dod", reason="DoD-2: DAG построен")
    ok = bool(plan.waves) and not plan.unmatched_outputs
    # каждое включённое — ровно в одной волне
    flat = [oid for w in plan.waves for oid in w]
    ok &= len(flat) == len(plan.executable_ops) == len(set(flat))
    # зависимости каждой волны закрыты предыдущими волнами/переиспользованием/
    # принятыми статусами реестра
    from .core import SATISFYING as SAT
    covered: set[str] = set()
    for wave in plan.waves:
        for oid in wave:
            for dep in deps.deps_of(oid):
                dep_ok = (dep in covered
                          or (plan.nodes.get(dep) is not None
                              and plan.nodes[dep].decision == "REUSED")
                          or reg.get(dep).status in SAT)
                if not dep_ok:
                    ok = False
        covered.update(wave)
    ev = {"waves": len(plan.waves), "executable": len(plan.executable_ops),
          "gates_in_plan": plan.gates_in_plan,
          "totals": plan.to_dict()["totals"]}
    return _check("DoD-2 DAG: валидные волны без циклов и перескоков зависимостей",
                  "PASS" if ok else "FAIL", ev)


# ================================================================ DoD-3
def dod3_reuse(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    data = json.loads(json.dumps(DEMO_INTENT))
    data["required_outputs"] = [data["required_outputs"][1]]  # сценарий: цепь из 3
    data["budget"] = {"max_ops": 24, "max_waves": 12, "max_retries": 2, "max_parallel": 2}
    intent = intent_from_dict(data)
    validate(intent)
    p1 = _planner(reg, deps).build(intent)
    n1 = len(p1.executable_ops)
    # принимаем артефакт для первой включённой операции цепи (не семени)
    target = p1.executable_ops[0]
    sig = inputs_signature({dep: "none" for dep in deps.deps_of(target)[:3]})
    art, created = arts.register(
        artifact_id=f"ART-{target}", type_=reg.get(target).family,
        content=b"DEMO-ACCEPTED-ARTIFACT", uri="out/dod/check-03/reused.txt",
        producer_task=target, seq=ledger.clock, verification_status="PASS",
        evidence_links=[f"inputs:{sig}"])
    ledger.append("artifact_registered",
                  {"artifact_id": art.versioned_id, "producer": target},
                  actor="dod", reason="DoD-3: принятый артефакт в реестре")
    p2 = _planner(reg, deps).build(intent, reuse_index={target: art})
    reused = p2.by_decision("REUSED")
    ok = target in reused and len(p2.executable_ops) == n1 - 1 and created
    return _check("DoD-3 reuse: совместимый принятый артефакт переиспользуется, "
                  "план сжимается без потери результата",
                  "PASS" if ok else "FAIL",
                  {"before_exec": n1, "after_exec": len(p2.executable_ops),
                   "reused": reused, "artifact": art.versioned_id})


# ================================================================ DoD-4
def dod4_concurrency(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    intent = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    ex = LocalExecutor(d / "run", arts, ledger)
    sch = Scheduler(reg, deps, sm, ledger, arts, ex,
                    budget=SchedulerBudget.from_intent(intent))
    rep = sch.run(plan, "dod-concurrency")
    wave_events = ledger.of_type("wave_executed")
    lanes_seen = [e["payload"]["lanes"] for e in wave_events]
    ok = (len(rep["executed"]) == len(plan.executable_ops)
          and rep["budget"]["used_ops"] <= intent.budget["max_ops"]
          and max(lanes_seen, default=0) >= 2
          and max(lanes_seen, default=0) <= intent.budget["max_parallel"]
          and not rep["blocked"] and not rep["retries"])
    return _check("DoD-4 concurrency: независимые задачи в параллельных лайнах "
                  "внутри бюджетов (max_parallel уважен)",
                  "PASS" if ok else "FAIL",
                  {"executed": len(rep["executed"]), "waves": rep["waves_used"],
                   "lanes_seen": lanes_seen,
                   "max_parallel": intent.budget["max_parallel"],
                   "budget_used": rep["budget"]["used_ops"],
                   "budget_limit": intent.budget["max_ops"]})


# ================================================================ DoD-5
def dod5_provenance(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    intent = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    ex = LocalExecutor(d / "run", arts, ledger)
    sch = Scheduler(reg, deps, sm, ledger, arts, ex,
                    budget=SchedulerBudget.from_intent(intent))
    rep = sch.run(plan, "dod-provenance")
    ok, missing = True, []
    for oid in rep["executed"]:
        kinds = {e["payload"]["to"] for e in ledger.transitions_of(oid)}
        if not {"IN_PROGRESS", "REVIEW", "APPROVED"} <= kinds:
            ok = False
            missing.append({"op": oid, "transitions": sorted(kinds)})
        art = arts.latest(f"ART-{oid}")
        if (art is None or art.producer_task != oid
                or len(art.content_hash) != 64 or not art.source_inputs):
            ok = False
            missing.append({"op": oid, "artifact": "нет/битая провенанс-запись"})
    return _check("DoD-5 provenance: каждый переход в журнале; у артефакта "
                  "производитель, родители и хэш",
                  "PASS" if ok else "FAIL",
                  {"executed": len(rep["executed"]), "violations": missing[:5],
                   "ledger_clock": ledger.clock})


# ================================================================ DoD-6
def dod6_evidence_gate(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    data = json.loads(json.dumps(DEMO_INTENT))
    data["required_outputs"] = [data["required_outputs"][0]]
    data["budget"] = {"max_ops": 24, "max_waves": 12, "max_retries": 1, "max_parallel": 2}
    intent = intent_from_dict(data)
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    ex = LocalExecutor(d / "run", arts, ledger,
                       omit_evidence_ops={plan.executable_ops[0]})
    sch = Scheduler(reg, deps, sm, ledger, arts, ex,
                    budget=SchedulerBudget.from_intent(intent))
    rep = sch.run(plan, "dod-evidence-gate")
    target = plan.executable_ops[0]
    final_status = reg.get(target).status
    reasons = [e["payload"].get("reason", "") for e in ledger.of_type("op_executed")
               if e["payload"]["op"] == target]
    blocked_evidence = any("доказательство отсутствует" in r for r in reasons)
    ok = final_status != "APPROVED" and target in rep["blocked"] + rep["retries"] \
        and blocked_evidence
    return _check("DoD-6 evidence gate: заявление без доказательства НЕ даёт APPROVED",
                  "PASS" if ok else "FAIL",
                  {"target": target, "final_status": final_status,
                   "rejection_reason": [r for r in reasons if r][:2]})


# ================================================================ DoD-7
def dod7_seeded_failure(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    intent = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    # дефект в корневой зависимости сценарной ветки (у неё резолвится цепь)
    story_seed = next(oid for oid in plan.executable_ops
                      if reg.get(oid).family == "STORY")
    root = deps.deps_of(story_seed)[0]                 # OPS-0052 — вход семени
    ex = LocalExecutor(d / "run", arts, ledger, fail_ops={root}, fail_attempts=99)
    sch = Scheduler(reg, deps, sm, ledger, arts, ex,
                    budget=SchedulerBudget(max_ops=48, max_waves=16,
                                           max_retries=1, max_parallel=3))
    rep = sch.run(plan, "dod-seeded-failure")
    recovery = GateEngine(reg, deps).recovery_plan(root, "засеянный дефект")
    science_seed = next(oid for oid in plan.executable_ops
                        if reg.get(oid).family in {"RESEARCH", "DATA"})
    ok = (reg.get(root).status not in {"APPROVED", "LOCKED"}
          and story_seed not in rep["executed"]             # потомок не исполнен
          and reg.get(story_seed).status == "BLOCKED"
          and story_seed in recovery["cascade_recheck"]
          and reg.get(science_seed).status == "APPROVED")    # независимая ветка жива
    preserved = [oid for oid in rep["executed"]
                 if oid not in recovery["cascade_recheck"]]
    return _check("DoD-7 recovery: засеянный отказ обнаружен; поражён только "
                  "каскад предка, независимая работа сохранена",
                  "PASS" if ok else "FAIL",
                  {"failed_root": root, "root_status": reg.get(root).status,
                   "blocked_descendant": story_seed,
                   "cascade_size": recovery["cascade_size"],
                   "preserved_executed": preserved[:6],
                   "executed_total": len(rep["executed"])})


# ================================================================ DoD-8
def dod8_resume(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    data = json.loads(json.dumps(DEMO_INTENT))
    data["required_outputs"] = [data["required_outputs"][1]]  # сценарий: цепь ≥2
    data["budget"] = {"max_ops": 24, "max_waves": 12, "max_retries": 2, "max_parallel": 2}
    intent = intent_from_dict(data)
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    assert len(plan.executable_ops) >= 2, "демо resume требует цепь ≥2 операций"
    seed = plan.executable_ops[-1]
    root = deps.deps_of(seed)[0]

    def fresh_sched(crash: set[str]) -> Scheduler:
        r2, d2, s2, l2, a2 = reg, deps, sm, ledger, arts   # тот же мир/журнал
        ex = LocalExecutor(d / "run", a2, l2, crash_ops=crash)
        return Scheduler(r2, d2, s2, l2, a2, ex,
                         budget=SchedulerBudget(max_ops=24, max_waves=12,
                                                max_retries=2, max_parallel=2))
    # прогон 1: прерывание среды после первой операции
    interrupted = False
    interrupt_reason = ""
    try:
        fresh_sched(crash=set()).run(plan, "dod-resume", abort_after_ops=1)
    except SchedulerInterrupted as e:
        interrupted = True
        interrupt_reason = str(e)
    # прогон 2: resume — сбой среды на семени (BLOCKED), остальное доисполняется
    rep2 = fresh_sched(crash={seed}).run(plan, "dod-resume")
    # прогон 3: resume — сбойная операция доисполняется БЕЗ дубликатов
    rep3 = fresh_sched(crash=set()).run(plan, "dod-resume")
    ok = interrupted
    ok &= rep2["skipped_resume"] and seed not in rep2["executed"]
    ok &= seed in rep3["executed"] and reg.get(seed).status == "APPROVED"
    ok &= reg.get(root).status == "APPROVED"
    # никаких дубликатов успешных исполнений (idempotency keys)
    ok_events = {}
    for e in ledger.of_type("op_executed"):
        if e["payload"]["ok"]:
            ok_events.setdefault(e["payload"]["op"], 0)
            ok_events[e["payload"]["op"]] += 1
    ok &= all(c == 1 for c in ok_events.values())
    return _check("DoD-8 resume: после прерывания состояние восстановлено из "
                  "журнала; доисполнение без дубликатов действий",
                  "PASS" if ok else "FAIL",
                  {"interrupted": interrupted, "interrupt_reason": interrupt_reason
                   if interrupted else "",
                   "run2_skipped": rep2["skipped_resume"],
                   "run3_completed": rep3["executed"],
                   "ok_events": ok_events})


# ================================================================ DoD-9
def dod9_learning(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    loop = LearningLoop(ledger)

    def evaluator(inputs: dict, rule: str) -> str:
        a, b = inputs["a"], inputs["b"]
        return ("a" if a <= b else "b") if rule == "prefer_smaller" else "a"

    cases = [{"case_id": "C1", "inputs": {"a": 5, "b": 3}, "expected": "b"},
             {"case_id": "C2", "inputs": {"a": 2, "b": 9}, "expected": "a"},
             {"case_id": "C3", "inputs": {"a": 7, "b": 7}, "expected": "a"}]
    good = ProcessProposal(
        proposal_id="PP-001", target="планировщик: выбор альтернативы",
        param="alternative_rule", change_old="prefer_first", change_new="prefer_smaller",
        evidence=["dod-run: DoD-4 перерасход лайнов при одинаковом приоритете"],
        regression_cases=cases, rollback="вернуть alternative_rule=prefer_first "
        "(предыдущее значение записано в change_old)")
    bad = ProcessProposal(
        proposal_id="PP-002", target="планировщик: выбор альтернативы",
        param="alternative_rule", change_old="prefer_smaller", change_new="prefer_first",
        evidence=["контрпример"], regression_cases=cases,
        rollback="вернуть prefer_smaller")
    loop.propose(good)
    loop.propose(bad)
    v_good = loop.prove(good, evaluator)
    v_bad = loop.prove(bad, evaluator)
    ok = v_good["adoptable"] and not v_bad["adoptable"]
    loop.adopt(good)
    try:
        loop.adopt(bad)
        ok = False            # принятие без доказательства должно быть запрещено
    except ValueError:
        pass
    ok &= loop.effective_param("alternative_rule", "prefer_first") == "prefer_smaller"
    ok &= good.status == "ADOPTED" and bad.status == "REJECTED"
    return _check("DoD-9 learning: улучшение принято ТОЛЬКО после регрессии; "
                  "худший вариант отвергнут; откат записан",
                  "PASS" if ok else "FAIL",
                  {"good": good.to_dict(), "bad": bad.to_dict(),
                   "effective_param": loop.effective_param("alternative_rule", "?")})


# ================================================================ DoD-10
def dod10_manifest(d: pathlib.Path) -> dict:
    reg, deps, sm, ledger, arts = _world(d)
    intent = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    validate(intent)
    plan = _planner(reg, deps).build(intent)
    ex = LocalExecutor(d / "run", arts, ledger)
    sch = Scheduler(reg, deps, sm, ledger, arts, ex,
                    budget=SchedulerBudget.from_intent(intent))
    rep = sch.run(plan, "dod-manifest")
    statuses = {oid: reg.get(oid).status for oid in plan.nodes
                if not oid.startswith("GAP::")}
    manifest = {
        "schema": "genesis-dod-run-manifest",
        "engine_version": ENGINE_VERSION,
        "intent_id": intent.intent_id,
        "profile": plan.profile,
        "ledger": str((d / "ledger.jsonl").relative_to(ENGINE_ROOT)),
        "plan_hash": hashlib.sha256(json.dumps(
            plan.to_dict(), ensure_ascii=False, sort_keys=True)
            .encode("utf-8")).hexdigest(),
        "statuses_hash": hashlib.sha256(json.dumps(
            statuses, ensure_ascii=False, sort_keys=True)
            .encode("utf-8")).hexdigest(),
    }
    (d / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True),
        encoding="utf-8")
    # воспроизведение ИЗ МАНИФЕСТА: свежий мир + перестройка плана + replay журнала
    reg2 = Registry()                                     # входное состояние мира (до прогона)
    deps2 = DependencyEngine(reg2)
    intent2 = intent_from_dict(json.loads(json.dumps(DEMO_INTENT)))
    validate(intent2)
    plan2 = _planner(reg2, deps2).build(intent2)
    plan_hash2 = hashlib.sha256(json.dumps(
        plan2.to_dict(), ensure_ascii=False, sort_keys=True)
        .encode("utf-8")).hexdigest()
    # статусы после прогона — восстановление из журнала (durable execution)
    reg3 = Registry()
    ledger2 = Ledger(d / "ledger.jsonl")
    applied = ledger2.replay(reg3)
    statuses2 = {oid: reg3.get(oid).status for oid in statuses
                 if oid in reg3.ops}
    statuses_hash2 = hashlib.sha256(json.dumps(
        statuses2, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    ok = (applied > 0 and plan_hash2 == manifest["plan_hash"]
          and statuses_hash2 == manifest["statuses_hash"])
    return _check("DoD-10 reproducibility: полный прогон воспроизводится из "
                  "манифеста (план и статусы байт-в-байт)",
                  "PASS" if ok else "FAIL",
                  {"manifest": manifest,
                   "replayed_events": applied,
                   "plan_hash_match": plan_hash2 == manifest["plan_hash"],
                   "statuses_hash_match": statuses_hash2 == manifest["statuses_hash"]})


# ================================================================ связка G0–G7
def gateops_snapshot(d: pathlib.Path) -> dict:
    """Сводка INT #178: связка ворот изделий и операций — прилагается к отчёту."""
    reg, deps, sm, ledger, arts = _world(d)
    binding = gate_binding(reg)
    align = product_gate_alignment(reg)
    return {"binding": binding, "alignment_products": len(align["products"])}


# ================================================================ главный прогон
def run_dod() -> dict:
    if DOD_DIR.exists():
        shutil.rmtree(DOD_DIR)
    checks = []
    for i, fn in enumerate([dod1_intents, dod2_dag, dod3_reuse, dod4_concurrency,
                            dod5_provenance, dod6_evidence_gate, dod7_seeded_failure,
                            dod8_resume, dod9_learning, dod10_manifest], start=1):
        cd = DOD_DIR / f"check-{i:02d}"
        cd.mkdir(parents=True, exist_ok=True)
        try:
            checks.append(fn(cd))
        except Exception as e:                     # честный FAIL, не маскировка
            checks.append(_check(f"DoD-{i} (исключение harness)", "FAIL",
                                 {"exception": f"{type(e).__name__}: {e}"}))
    passed = sum(1 for c in checks if c["verdict"] == "PASS")
    report = {
        "schema": "genesis-dod-report",
        "engine_version": ENGINE_VERSION,
        "source_tz": "GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md §7",
        "passed": passed, "total": len(checks),
        "all_pass": passed == len(checks),
        "checks": checks,
        "gateops": gateops_snapshot(DOD_DIR / "gateops"),
    }
    DOD_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True),
        encoding="utf-8")
    return report
