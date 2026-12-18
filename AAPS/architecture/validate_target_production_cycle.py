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
    cross = data.get("cross_cutting_processes", [])
    ids = [row.get("source_id") for row in cross]
    if ids != list(range(1561, 1586)):
        errors.append("cross-cutting source IDs must preserve exact range 1561-1585")
    if len(cross) != 25:
        errors.append("exactly 25 source cross-cutting processes must be preserved")
    phases = data.get("phases", [])
    phase_ids = [p.get("id") for p in phases]
    if len(phase_ids) != len(set(phase_ids)) or len(phase_ids) != 10:
        errors.append("phase IDs must be unique and contain P00-P09")
    if set(phase_ids) != {f"P{i:02d}" for i in range(10)}:
        errors.append("phase IDs must be exactly P00-P09")
    gates = data.get("gates", [])
    gate_ids = [g.get("id") for g in gates]
    if gate_ids != [f"G{i:02d}" for i in range(1, 17)]:
        errors.append("source gate identities G01-G16 must be retained in order")
    if len(gate_ids) != len(set(gate_ids)):
        errors.append("gate IDs must be unique")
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
    if not data.get("reuse_boundaries"):
        errors.append("reuse boundaries are required")
    if not data.get("pilot_acceptance"):
        errors.append("pilot acceptance criteria are required")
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
    print("VALID: P00-P09; G01-G16; source 71 stages/1585 positions; 25 cross-cutting processes; canonical=false; execution=false")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
