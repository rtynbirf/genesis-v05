"""GENESIS DEV-LEIIE-011: validate learning/entertainment/information design."""
from __future__ import annotations

REQUIRED_TEXT = (
    "primary_purpose", "audience_profile_ref", "balance_statement",
    "content_truth_table_ref", "evaluation_protocol"
)
REQUIRED_LISTS = (
    "learning_objectives", "narrative_integration",
    "entertainment_beats", "accessibility_checks"
)


def validate_learning_entertainment_record(record: dict) -> dict:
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
    if record.get("upstream_items_1_to_10_approved") is not True:
        errors.append("approved upstream items 1-10 are required")
    if record.get("factual_claims_verified") is not True:
        errors.append("factual claims must be verified or explicitly marked uncertain")
    if record.get("claims_guaranteed_learning") is True:
        errors.append("learning outcomes cannot be guaranteed from viewing alone")
    if record.get("fiction_reality_reviewed") is not True:
        warnings.append("fiction/reality boundary review pending")
    if record.get("minor_audience") is True and record.get("safeguarding_reviewed") is not True:
        warnings.append("minor-audience safeguarding review pending")
    if record.get("human_creative_approved") is not True:
        warnings.append("human creative approval pending")
    status = "BLOCKED" if errors else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    return {"engine_id": "DEV-LEIIE-011", "version": "1.0.0",
            "status": status, "errors": errors, "warnings": warnings,
            "requires_human_approval": True}
