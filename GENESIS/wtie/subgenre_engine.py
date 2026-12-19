"""GENESIS DEV-SGGCE-008: subgenre and hybrid-genre validation."""
from __future__ import annotations

ROLES = {"PRIMARY", "SUPPORTING", "LOCAL", "EXPERIMENTAL"}
RELATIONS = {"SUBGENRE_OF", "FUSION_WITH", "COEXISTS_WITH",
             "FRAME_SWITCH", "CONTRASTS_WITH", "REJECTED_AS_LABEL"}
DECISIONS = {"HONOR", "VARY", "SUBVERT", "NOT_APPLICABLE"}


def validate_subgenre_map(data: dict) -> dict:
    if not isinstance(data, dict):
        raise TypeError("data must be a dictionary")
    errors, warnings = [], []
    parent = data.get("parent_genre_record", {})
    if not isinstance(parent, dict) or parent.get("status") != "APPROVED":
        errors.append("approved item-7 parent genre record required")

    components = data.get("components", [])
    if not isinstance(components, list):
        errors.append("components must be a list")
        components = []
    ids = set()
    for i, c in enumerate(components):
        if not isinstance(c, dict):
            errors.append(f"components[{i}] must be an object")
            continue
        cid = str(c.get("component_id", "")).strip()
        if not cid or cid in ids:
            errors.append(f"components[{i}] missing or duplicate component_id")
        ids.add(cid)
        if str(c.get("role", "")).upper() not in ROLES:
            errors.append(f"{cid}: invalid role")
        if not str(c.get("narrative_function", "")).strip():
            warnings.append(f"{cid}: narrative_function missing")
        if not c.get("evidence"):
            warnings.append(f"{cid}: evidence missing")
        if str(c.get("role", "")).upper() == "EXPERIMENTAL":
            warnings.append(f"{cid}: experimental label remains provisional")

    relations = data.get("relations", [])
    if not isinstance(relations, list):
        errors.append("relations must be a list")
        relations = []
    for i, rel in enumerate(relations):
        if not isinstance(rel, dict):
            errors.append(f"relations[{i}] must be an object")
            continue
        kind = str(rel.get("type", "")).upper()
        if kind not in RELATIONS:
            errors.append(f"relations[{i}] invalid relation type")
        if rel.get("from") not in ids or rel.get("to") not in ids:
            errors.append(f"relations[{i}] references unknown component")
        if kind in {"FUSION_WITH", "CONTRASTS_WITH", "FRAME_SWITCH"} and not str(
            rel.get("rationale", "")
        ).strip():
            warnings.append(f"relations[{i}] requires creative rationale")

    if data.get("audience_promise_reviewed") is not True:
        warnings.append("audience promise impact review pending")
    if data.get("age_suitability_reviewed") is not True:
        warnings.append("age suitability must be reviewed independently")
    if data.get("compatibility_reviewed") is not True:
        warnings.append("genre compatibility review pending")
    if data.get("human_approved") is not True:
        warnings.append("human creative approval pending")

    status = "BLOCKED" if errors else (
        "NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL"
    )
    return {"engine_id": "DEV-SGGCE-008", "version": "1.0.0",
            "status": status, "errors": errors, "warnings": warnings,
            "requires_human_approval": True}
