"""GENESIS DEV-EEAVE-010: validate emotional experience design records."""
from __future__ import annotations

REQUIRED_TEXT = (
    "intended_experience", "audience_profile_ref", "artistic_concept_ref",
    "emotional_arc_summary", "test_protocol"
)
REQUIRED_LISTS = (
    "emotional_beats", "audiovisual_contributions",
    "age_safeguards", "uncertainties"
)


def validate_emotional_experience(record: dict) -> dict:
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
    if record.get("upstream_items_1_to_9_approved") is not True:
        errors.append("approved upstream items 1-9 are required")
    if record.get("claims_guaranteed_emotion") is True:
        errors.append("audience emotional response cannot be guaranteed")
    if record.get("minor_audience") is True and record.get("safeguarding_reviewed") is not True:
        warnings.append("minor-audience safeguarding review pending")
    if record.get("ethical_testing_reviewed") is not True:
        warnings.append("ethical audience-testing review pending")
    if record.get("human_creative_approved") is not True:
        warnings.append("human creative approval pending")
    status = "BLOCKED" if errors else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    return {"engine_id": "DEV-EEAVE-010", "version": "1.0.0",
            "status": status, "errors": errors, "warnings": warnings,
            "requires_human_approval": True}
