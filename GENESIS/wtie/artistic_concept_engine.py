"""GENESIS DEV-ACSIE-009: artistic concept record validation."""
from __future__ import annotations

REQUIRED_TEXT = ("artistic_thesis", "audience_experience", "world_contract",
                 "concept_direction", "proof_of_concept")
REQUIRED_LISTS = ("narrative_functions", "reference_provenance",
                  "invariants", "flexible_variables", "alternatives_considered")


def validate_artistic_concept(record: dict) -> dict:
    if not isinstance(record, dict):
        raise TypeError("record must be a dictionary")
    errors, warnings = [], []
    for field in REQUIRED_TEXT:
        if not str(record.get(field, "")).strip():
            errors.append(f"{field} is required")
    for field in REQUIRED_LISTS:
        value = record.get(field)
        if not isinstance(value, list):
            errors.append(f"{field} must be a list")
        elif not value:
            warnings.append(f"{field} is empty")
    if record.get("upstream_items_1_to_8_approved") is not True:
        errors.append("approved upstream items 1-8 and version references are required")
    if record.get("representative_scene_tested") is not True:
        warnings.append("concept has not been tested in a representative scene")
    if record.get("rights_reviewed") is not True:
        warnings.append("reference rights/provenance review pending")
    if record.get("feasibility_reviewed") is not True:
        warnings.append("production feasibility review pending")
    if record.get("human_creative_approved") is not True:
        warnings.append("creative human approval pending")
    status = "BLOCKED" if errors else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    return {"engine_id": "DEV-ACSIE-009", "version": "1.0.0",
            "status": status, "errors": errors, "warnings": warnings,
            "requires_human_approval": True}
