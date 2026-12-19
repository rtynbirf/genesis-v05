"""GENESIS DEV-GGIE-007: evidence-aware genre identity validator."""
from __future__ import annotations

GENRE_STATUSES = {"PROPOSED","APPROVED","UNCLASSIFIED","REVIEW_REQUIRED"}
CONVENTION_DECISIONS = {"HONOR","VARY","SUBVERT","NOT_APPLICABLE"}


def validate_genre_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise TypeError("record must be a dictionary")
    errors, warnings = [], []
    status = str(record.get("status", "PROPOSED")).upper()
    primary = str(record.get("primary_genre", "")).strip()
    if status not in GENRE_STATUSES:
        errors.append("invalid genre status")
    if status == "APPROVED" and not primary:
        errors.append("approved record requires primary_genre")
    if status == "UNCLASSIFIED" and primary:
        errors.append("UNCLASSIFIED record must not assign primary_genre")
    if not str(record.get("audience_promise", "")).strip():
        warnings.append("audience promise is missing")
    if not record.get("evidence"):
        warnings.append("genre evidence is missing")
    if record.get("is_animation_medium_mistaken_for_genre") is True:
        errors.append("animation is a medium/method, not a genre")
    secondary = record.get("secondary_genres", [])
    if not isinstance(secondary, list):
        errors.append("secondary_genres must be a list")
        secondary = []
    for i, item in enumerate(secondary):
        if not isinstance(item, dict) or not str(item.get("name", "")).strip():
            errors.append(f"secondary_genres[{i}] requires a name")
        elif not str(item.get("narrative_function", "")).strip():
            warnings.append(f"secondary_genres[{i}] needs narrative_function")
    conventions = record.get("conventions", [])
    if not isinstance(conventions, list):
        errors.append("conventions must be a list")
        conventions = []
    for i, item in enumerate(conventions):
        if not isinstance(item, dict):
            errors.append(f"conventions[{i}] must be an object")
            continue
        decision = str(item.get("decision", "")).upper()
        if decision not in CONVENTION_DECISIONS:
            errors.append(f"conventions[{i}] has invalid decision")
        if decision in {"VARY","SUBVERT"} and not str(item.get("rationale", "")).strip():
            warnings.append(f"conventions[{i}] needs rationale")
    if record.get("audience_age_reviewed") is not True:
        warnings.append("audience/age suitability not separately reviewed")
    if record.get("human_approved") is not True:
        warnings.append("creative human approval pending")
    result_status = "BLOCKED" if errors else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    return {"engine_id":"DEV-GGIE-007","version":"1.0.0",
            "status":result_status,"errors":errors,"warnings":warnings,
            "requires_human_approval":True}
