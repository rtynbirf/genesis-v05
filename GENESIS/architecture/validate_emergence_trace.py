#!/usr/bin/env python3
"""Validate the GENESIS emergence ontology and its bounded scenario traces."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY = ROOT / "GENESIS/architecture/GENESIS_EMERGENCE_CONTRACT.v1.0.json"
TRACE = ROOT / "GENESIS/production/apo-chemu/GENESIS_EMERGENCE_TRACE.v1.0.json"
PIPELINE = ROOT / "GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json"
EVENT_SCHEMA = ROOT / "GENESIS/architecture/GENESIS_EVENT_SCHEMA.v1.0.json"
EVENT_LEDGER = ROOT / "GENESIS/production/apo-chemu/GENESIS_EVENT_LEDGER.v1.1.jsonl"
FOUNDATIONAL = {"EMERGE", "DIFFERENTIATE", "INTERACT", "CHANGE", "RECUR"}
SECONDARY = {"DISCOVER_PATTERN", "ORGANIZE", "VERIFY", "GENERALIZE", "TRANSMIT", "RECONFIGURE", "GENERATE"}
EXPECTED = FOUNDATIONAL | SECONDARY

def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def validate() -> list[str]:
    errors: list[str] = []
    ontology, trace = load(ONTOLOGY), load(TRACE)
    runtime_path = ontology.get("event_graph_runtime")
    if not runtime_path or not (ROOT / runtime_path).is_file():
        errors.append("ontology must reference an existing event graph runtime")
    graph_semantics = ontology.get("event_graph_semantics", {})
    if graph_semantics.get("append_only") is not True:
        errors.append("event graph must be append-only")
    if graph_semantics.get("branching") is not True or graph_semantics.get("multi_parent_merge") is not True:
        errors.append("event graph must support parallel branches and merges")
    if graph_semantics.get("cross_process_transfer_requires") != "TRANSMIT":
        errors.append("cross-process transfer must require TRANSMIT")
    if set(ontology.get("foundational_dynamics", [])) != FOUNDATIONAL:
        errors.append("contract must declare the exact five foundational dynamics")
    if set(ontology.get("secondary_operations", [])) != SECONDARY:
        errors.append("contract must declare the exact seven secondary operations")
    if FOUNDATIONAL & SECONDARY or FOUNDATIONAL | SECONDARY != EXPECTED:
        errors.append("foundational and secondary operator classes must be disjoint and complete")
    hierarchy = ontology.get("operator_hierarchy", {})
    if hierarchy.get("foundational_count") != 5 or hierarchy.get("secondary_count") != 7:
        errors.append("contract must preserve the 5+7 operator hierarchy")
    ops = ontology.get("operators", [])
    ids = [x.get("id") for x in ops]
    if set(ids) != EXPECTED or len(ids) != len(EXPECTED):
        errors.append("ontology must contain exactly the 12 unique generative operators")
    rules = ontology.get("rules", {})
    if rules.get("operator_order_is_binding") is not False:
        errors.append("operator order must remain non-binding")
    if rules.get("all_operators_required_per_scenario") is not False:
        errors.append("all operators must not be forced into every scenario")
    if trace.get("sequence_policy") != "CAUSAL_GRAPH_NOT_FIXED_ORDER":
        errors.append("scenario trace must declare a causal graph, not a fixed sequence")
    for required_path in (EVENT_SCHEMA, EVENT_LEDGER):
        if not required_path.is_file():
            errors.append(f"required event artifact missing: {required_path.name}")
    pipeline = load(PIPELINE)
    registry_contract = pipeline.get("genesis_emergence", {})
    if registry_contract.get("scenario_trace") != "GENESIS_EMERGENCE_TRACE.v1.0.json":
        errors.append("production registry must point to the emergence scenario trace")
    if registry_contract.get("semantics") != "CAUSAL_GRAPH_NOT_FIXED_ORDER":
        errors.append("production registry must preserve non-linear causal semantics")
    if registry_contract.get("gates_authority") != "G0-G7_UNCHANGED":
        errors.append("production registry must preserve G0-G7 authority")
    if registry_contract.get("event_ledger") != "GENESIS_EVENT_LEDGER.v1.1.jsonl":
        errors.append("production registry must point to the GENESIS event ledger")
    scenarios = trace.get("scenarios", [])
    if {s.get("product_id") for s in scenarios} != {"apo-chemu-001", "apo-chemu-002", "apo-chemu-003"}:
        errors.append("scenario trace must cover EP001, EP002 and EP003 exactly")
    for scenario in scenarios:
        product = (pipeline.get("products") or {}).get(scenario.get("product_id"))
        if not product or product.get("emergence_trace") != "GENESIS_EMERGENCE_TRACE.v1.0.json":
            errors.append(f"{scenario.get('product_id')}: production registry trace pointer missing")
        script = ROOT / "GENESIS/production/apo-chemu" / scenario.get("script", "")
        if not script.is_file():
            errors.append(f"{scenario.get('product_id')}: screenplay missing: {script.name}")
            continue
        text = script.read_text(encoding="utf-8")
        records = scenario.get("operators", [])
        record_ids = [r[0] for r in records if isinstance(r, list) and len(r) == 3]
        if set(record_ids) != EXPECTED or len(record_ids) != len(EXPECTED):
            errors.append(f"{scenario.get('product_id')}: trace must map all 12 operators exactly once")
        for record in records:
            if not isinstance(record, list) or len(record) != 3:
                errors.append(f"{scenario.get('product_id')}: malformed operator record: {record!r}")
                continue
            op, anchor, explanation = record
            anchors = [item.strip() for item in anchor.split(";")] if isinstance(anchor, str) else []
            if not anchors or any(not item or item not in text for item in anchors):
                errors.append(f"{scenario.get('product_id')}: screenplay anchor missing for {op}: {anchor}")
            if not isinstance(explanation, str) or not explanation.strip():
                errors.append(f"{scenario.get('product_id')}: explanation missing for {op}")
    try:
        event_rows = [json.loads(line) for line in EVENT_LEDGER.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"event ledger unreadable: {exc}")
        event_rows = []
    event_ids = [row.get("event_id") for row in event_rows]
    if len(event_ids) != len(set(event_ids)):
        errors.append("event ledger contains duplicate event_id values")
    expected_scripts = {}
    for scenario in scenarios:
        for operator, anchor, _ in scenario.get("operators", []):
            expected_scripts[(scenario.get("product_id"), operator, anchor)] = scenario.get("script")
    expected_events = set(expected_scripts)
    actual_events = {
        (row.get("product_id"), row.get("operator"), row.get("scene_anchor"))
        for row in event_rows
    }
    if actual_events != expected_events or len(event_rows) != len(expected_events):
        errors.append("event ledger must contain exactly one event for each scenario/operator/anchor mapping")
    for row in event_rows:
        event_id = row.get("event_id", "<missing-event-id>")
        key = (row.get("product_id"), row.get("operator"), row.get("scene_anchor"))
        expected_script = expected_scripts.get(key)
        if not expected_script:
            errors.append(f"{event_id}: event has no matching scenario trace")
        elif row.get("screenplay") != expected_script:
            errors.append(f"{event_id}: screenplay does not match canonical scenario trace")
        expected_path = f"GENESIS/production/apo-chemu/{expected_script}" if expected_script else None
        evidence = row.get("evidence")
        if not isinstance(evidence, list) or not any(
            item.get("kind") == "SCREENPLAY_ANCHOR"
            and item.get("path") == expected_path
            and item.get("anchor") == row.get("scene_anchor")
            for item in evidence if isinstance(item, dict)
        ):
            errors.append(f"{event_id}: evidence must bind the exact screenplay path and anchor")
        for field in ("trigger", "transformation", "output", "uncertainty"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"{event_id}: missing event field {field}")
        if row.get("event_layer") != "SCENARIO_DESIGN":
            errors.append(f"{event_id}: event_layer must be SCENARIO_DESIGN")
        if row.get("runtime_observed") is not False or row.get("production_approval") is not False:
            errors.append(f"{event_id}: scenario design event must not claim runtime observation or approval")
        if row.get("status") != "SCENARIO_TRACE_ONLY":
            errors.append(f"{event_id}: unexpected event status")
    return errors

if __name__ == "__main__":
    problems = validate()
    if problems:
        print("GENESIS emergence validation: FAIL")
        for problem in problems:
            print(" -", problem)
        raise SystemExit(1)
    print("GENESIS emergence validation: PASS (12 operators; 3 scenario traces; screenplay anchors)")
