#!/usr/bin/env python3
"""Integrity checks for the non-canonical AAPS target production cycle blueprint."""
from __future__ import annotations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
BLUEPRINT = ROOT / "AAPS/architecture/target_production_cycle.v0.1.0.json"
REGISTRY = ROOT / "AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json"

def validate(data: dict, registry: dict) -> list[str]:
    errors: list[str] = []
    if data.get("schema") != "aaps.target-production-cycle":
        errors.append("invalid blueprint schema")
    if data.get("blueprint_id") != "AAPS-TARGET-PRODUCTION-CYCLE-001":
        errors.append("invalid blueprint ID")
    if data.get("status") != "PROPOSED_TARGET_MODEL":
        errors.append("blueprint must remain proposed")
    authority = data.get("authority", {})
    for key in ("canonical", "execution_authority", "production_write_authority", "approval_authority"):
        if authority.get(key) is not False:
            errors.append(f"{key} must remain false")
    source = data.get("source_basis", {}).get("production_inventory", {})
    if source.get("stages") != 71 or source.get("numbered_positions") != 1585:
        errors.append("source inventory counts must remain 71 stages / 1585 positions")
    if source.get("repository_path") != "AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt":
        errors.append("immutable source snapshot path is missing")
    position_registry = data.get("source_basis", {}).get("position_registry", {})
    if position_registry.get("id") != "AAPS-SOURCE-POSITION-REGISTRY-001" or position_registry.get("records") != 1585:
        errors.append("complete source-position registry reference is required")
    if position_registry.get("status") != "NORMALIZED_NOT_ASSESSED":
        errors.append("source positions must remain unassessed by normalization")
    execution = data.get("execution_semantics", {})
    if execution.get("model") != "EMERGENT_CAPABILITY_GRAPH":
        errors.append("execution model must remain emergent capability graph")
    if "not chronological domains" not in execution.get("domain_catalogue", ""):
        errors.append("P00-P09 must be explicitly non-chronological domains")
    if "not normative" not in execution.get("external_reference_policy", ""):
        errors.append("external organizations must remain non-normative")
    stage_rows = data.get("stage_catalogue", [])
    stage_ids = [row.get("source_stage") for row in stage_rows]
    if len(stage_rows) != 71 or stage_ids != list(range(1, 72)):
        errors.append("all 71 source stages must be preserved in exact order")
    domain_ids = {row.get("id") for row in data.get("domains", [])}
    if len(domain_ids) != 10 or domain_ids != {f"P{i:02d}" for i in range(10)}:
        errors.append("domain IDs must be exactly P00-P09")
    for row in stage_rows:
        if row.get("target_domain") not in domain_ids:
            errors.append(f"stage {row.get('source_stage')} maps to unknown target domain")
    if next((row.get("target_domain") for row in stage_rows if row.get("source_stage") == 2), None) != "P01":
        errors.append("source stage 2 must map to research domain P01")
    cross = data.get("cross_cutting_processes", [])
    cross_ids = [row.get("source_id") for row in cross]
    if cross_ids != list(range(1561, 1586)) or len(cross) != 25:
        errors.append("25 cross-cutting source IDs must preserve exact range 1561-1585")
    gates = data.get("gates", [])
    gate_ids = [gate.get("id") for gate in gates]
    if gate_ids != [f"G{i:02d}" for i in range(1, 17)]:
        errors.append("source gate identities G01-G16 must be retained in order")
    if len(gate_ids) != len(set(gate_ids)):
        errors.append("gate IDs must be unique")
    for gate in gates:
        for field in ("accountable_role", "inputs", "acceptance_criteria", "outputs", "gate_class", "failure_action"):
            if not gate.get(field):
                errors.append(f"{gate.get('id')}: gate contract missing {field}")
    crosswalk = data.get("genesis_gate_crosswalk", [])
    if [row.get("id") for row in crosswalk] != [f"G{i}" for i in range(8)]:
        errors.append("GENESIS G0-G7 crosswalk must preserve all eight source gates")
    if len(data.get("failure_modes", [])) < 10:
        errors.append("initial failure-mode catalogue must contain at least 10 entries")
    if data.get("iteration_policy", {}).get("universal_numeric_limit") is not None:
        errors.append("universal numeric iteration limit must remain unset until pilot evidence")
    if not {"CORE", "STANDARD", "FULL"}.issubset({p.get("id") for p in data.get("profiles", [])}):
        errors.append("CORE/STANDARD/FULL profiles are required")
    if not data.get("production_modes"):
        errors.append("production mode branches are required")
    registry_ids = {row.get("id") for row in registry.get("cycles", [])}
    context_ids = set(data.get("existing_cycle_context", {}).get("known_ids", []))
    if not context_ids.issubset(registry_ids):
        errors.append("blueprint references a cycle ID absent from the reconstruction")
    if data.get("existing_cycle_context", {}).get("new_cycle_ids_created") != []:
        errors.append("target blueprint must not mint new cycle IDs")
    if data.get("source_basis", {}).get("review_dossier", {}).get("id") != "AAPS-SOURCE-REVIEW-001":
        errors.append("source review dossier reference is missing or incorrect")
    if not data.get("reuse_boundaries") or not data.get("pilot_acceptance"):
        errors.append("reuse boundaries and pilot acceptance criteria are required")
    return errors

def main() -> int:
    try:
        data = json.loads(BLUEPRINT.read_text(encoding="utf-8"))
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(data, registry)
    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors), file=sys.stderr)
        return 1
    print("VALID: P00-P09; 71 stages; G01-G16; GENESIS G0-G7; 1585 positions; 25 cross-cutting processes; 10 failure modes; canonical=false; execution=false")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
