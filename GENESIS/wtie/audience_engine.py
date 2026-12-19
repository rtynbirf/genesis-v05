"""Audience Context Intelligence Engine (ACIE), GENESIS DEV-ACIE-003.

Validates evidence-labelled audience segments. It intentionally keeps age-band
selection outside this engine (source list item 4) and separates viewers from
caregivers, educators, purchasers and gatekeepers.
"""
from __future__ import annotations

ROLES = {"VIEWER", "CO_VIEWER", "CAREGIVER", "EDUCATOR",
         "PURCHASER", "GATEKEEPER", "OTHER"}
PRIORITIES = {"PRIMARY", "SECONDARY", "OUT_OF_SCOPE"}
CONFIDENCE = {"HIGH", "MEDIUM", "LOW", "UNKNOWN"}
EVIDENCE = {"OBSERVED", "SOURCED", "HYPOTHESIS", "UNKNOWN"}
CONTEXTS = {"ALONE", "CO_VIEWING", "CLASSROOM", "GROUP", "BACKGROUND", "UNKNOWN"}


def _norm(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def validate_audience_profile(profile: dict) -> dict:
    if not isinstance(profile, dict):
        raise TypeError("profile must be a dictionary")
    segments = profile.get("segments", [])
    if not isinstance(segments, list):
        raise TypeError("segments must be a list")

    errors, warnings, normalized = [], [], []
    ids, primary_viewers = set(), []
    if not segments:
        errors.append("at least one audience segment is required")
    for i, segment in enumerate(segments):
        if not isinstance(segment, dict):
            errors.append(f"segment[{i}] must be an object")
            continue
        sid = str(segment.get("segment_id", "")).strip()
        if not sid:
            errors.append(f"segment[{i}] missing segment_id")
        elif sid in ids:
            errors.append(f"duplicate segment_id: {sid}")
        ids.add(sid)

        role = _norm(segment.get("role"))
        priority = _norm(segment.get("priority"))
        confidence = _norm(segment.get("confidence"))
        if role not in ROLES:
            errors.append(f"{sid}: invalid role {role}")
        if priority not in PRIORITIES:
            errors.append(f"{sid}: invalid priority {priority}")
        if confidence not in CONFIDENCE:
            errors.append(f"{sid}: invalid confidence {confidence}")
        if role == "VIEWER" and priority == "PRIMARY":
            primary_viewers.append(sid)
            if not str(segment.get("priority_rationale", "")).strip():
                errors.append(f"{sid}: primary viewer selection requires priority_rationale")

        fields = {}
        for key in ("needs", "motivations", "viewing_context", "barriers"):
            value = segment.get(key, [])
            if not isinstance(value, list):
                errors.append(f"{sid}: {key} must be a list")
                value = []
            fields[key] = value

        context_values = {_norm(x) for x in fields["viewing_context"]}
        invalid_contexts = context_values - CONTEXTS
        if invalid_contexts:
            errors.append(f"{sid}: invalid viewing_context {sorted(invalid_contexts)}")

        provenance = segment.get("field_evidence", {})
        if not isinstance(provenance, dict):
            errors.append(f"{sid}: field_evidence must be an object")
            provenance = {}
        evidence_fields = {"needs", "motivations", "viewing_context", "barriers"}
        for field in sorted(evidence_fields):
            if field not in provenance:
                errors.append(f"{sid}: missing evidence label for {field}")
                continue
            label = provenance[field]
            if _norm(label) not in EVIDENCE:
                errors.append(f"{sid}: invalid evidence label for {field}")
            elif _norm(label) == "HYPOTHESIS":
                warnings.append(f"{sid}: {field} is a hypothesis, not validated evidence")
            elif not fields[field] and _norm(label) != "UNKNOWN":
                errors.append(f"{sid}: empty {field} must be explicitly labelled UNKNOWN")
        for field in provenance:
            if field not in evidence_fields:
                warnings.append(f"{sid}: unknown evidence field {field}")

        if priority in {"PRIMARY", "SECONDARY"} and (
            not fields["needs"] or not fields["motivations"]
        ):
            warnings.append(f"{sid}: needs or motivations remain undocumented")
        if confidence == "UNKNOWN":
            warnings.append(f"{sid}: confidence is unknown")
        if segment.get("synthetic_only") is True and priority == "PRIMARY":
            errors.append(f"{sid}: synthetic-only persona cannot be approved as primary evidence")

        # Age and platform are owned by separate source-list items.
        if "age_range" in segment:
            warnings.append(f"{sid}: age_range is out of scope; route to item 4")
        if "platform" in segment:
            warnings.append(f"{sid}: platform is out of scope; route to item 5")

        normalized.append({
            **segment, "role": role, "priority": priority,
            "confidence": confidence, **fields
        })

    if segments and not primary_viewers:
        errors.append("at least one PRIMARY VIEWER segment is required")
    if len(primary_viewers) > 1:
        errors.append("multiple PRIMARY VIEWER segments require explicit human resolution")

    if profile.get("includes_children") is True:
        safeguards = profile.get("child_research_safeguards", {})
        if not isinstance(safeguards, dict) or not all(
            safeguards.get(k) is True
            for k in ("guardian_consent", "data_minimization", "age_appropriate_method")
        ):
            errors.append("child audience research requires guardian consent, data minimization and age-appropriate methods")

    status = "NEEDS_HUMAN_REVIEW" if errors else (
        "NEEDS_RESEARCH" if warnings else "READY_FOR_APPROVAL"
    )
    return {
        "engine_id": "DEV-ACIE-003",
        "engine_version": "1.0.0",
        "segments": normalized,
        "primary_viewer_segment_ids": primary_viewers,
        "errors": errors,
        "warnings": warnings,
        "status": status,
        "requires_human_approval": True,
    }
