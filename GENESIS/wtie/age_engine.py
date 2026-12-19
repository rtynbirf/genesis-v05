"""Developmental Audience Calibration Engine (DACE), GENESIS DEV-DACE-004.

Validates proposed intended age bands and evidence/safeguarding metadata.
It does not diagnose children or assume age is a deterministic proxy for ability.
"""
from __future__ import annotations

DIMENSIONS = {
    "language", "narrative", "attention_load", "memory_load",
    "symbolic_reasoning", "socio_emotional", "sensory", "autonomy"
}
SUITABILITY = {
    "themes", "fear_threat", "violence", "language", "sensory_intensity",
    "pace", "complexity", "imitation_risk", "commercial_pressure"
}
CONFIDENCE = {"HIGH", "MEDIUM", "LOW", "UNKNOWN"}
EVIDENCE = {"OBSERVED", "SOURCED", "HYPOTHESIS", "UNKNOWN"}
ROLES = {"PRIMARY", "SECONDARY"}
VIEWING = {"INDEPENDENT", "CO_VIEWING", "EITHER", "UNKNOWN"}
SCAFFOLDING = {"REQUIRED", "RECOMMENDED", "NOT_ASSUMED", "UNKNOWN"}


def _norm(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def validate_age_profile(profile: dict) -> dict:
    if not isinstance(profile, dict):
        raise TypeError("profile must be a dictionary")
    bands = profile.get("age_bands", [])
    if not isinstance(bands, list):
        raise TypeError("age_bands must be a list")
    errors, warnings, normalized = [], [], []
    ids, primary_count = set(), 0

    for i, band in enumerate(bands):
        if not isinstance(band, dict):
            errors.append(f"age_bands[{i}] must be an object")
            continue
        bid = str(band.get("band_id", "")).strip()
        if not bid:
            errors.append(f"age_bands[{i}] missing band_id")
        elif bid in ids:
            errors.append(f"duplicate band_id: {bid}")
        ids.add(bid)

        low, high = band.get("min_age_months"), band.get("max_age_months")
        if not isinstance(low, int) or isinstance(low, bool) or low < 0:
            errors.append(f"{bid}: min_age_months must be a non-negative integer")
        if not isinstance(high, int) or isinstance(high, bool) or high < 0:
            errors.append(f"{bid}: max_age_months must be a non-negative integer")
        if isinstance(low, int) and isinstance(high, int) and high < low:
            errors.append(f"{bid}: max_age_months must be >= min_age_months")

        role = _norm(band.get("intended_role"))
        confidence = _norm(band.get("confidence"))
        viewing = _norm(band.get("viewing_assumption"))
        scaffolding = _norm(band.get("caregiver_scaffolding"))
        if role not in ROLES:
            errors.append(f"{bid}: invalid intended_role")
        if role == "PRIMARY":
            primary_count += 1
        if confidence not in CONFIDENCE:
            errors.append(f"{bid}: invalid confidence")
        if viewing not in VIEWING:
            errors.append(f"{bid}: invalid viewing_assumption")
        if scaffolding not in SCAFFOLDING:
            errors.append(f"{bid}: invalid caregiver_scaffolding")

        dims = band.get("developmental_dimensions", {})
        if not isinstance(dims, dict):
            errors.append(f"{bid}: developmental_dimensions must be an object")
            dims = {}
        missing_dims = DIMENSIONS - set(dims)
        if missing_dims:
            warnings.append(f"{bid}: developmental dimensions not assessed: {sorted(missing_dims)}")

        suitability = band.get("content_suitability", {})
        if not isinstance(suitability, dict):
            errors.append(f"{bid}: content_suitability must be an object")
            suitability = {}
        missing_suitability = SUITABILITY - set(suitability)
        if missing_suitability:
            warnings.append(f"{bid}: suitability dimensions not assessed: {sorted(missing_suitability)}")

        evidence_type = _norm(band.get("evidence_type"))
        if evidence_type not in EVIDENCE:
            errors.append(f"{bid}: invalid evidence_type")
        if evidence_type == "HYPOTHESIS":
            warnings.append(f"{bid}: age-band rationale is a hypothesis, not validated evidence")
        if band.get("synthetic_only") is True and role == "PRIMARY":
            errors.append(f"{bid}: synthetic-only evidence cannot approve a primary age band")
        if not str(band.get("rationale", "")).strip():
            errors.append(f"{bid}: missing rationale")
        if confidence == "UNKNOWN":
            warnings.append(f"{bid}: confidence is unknown")

        normalized.append({
            **band, "intended_role": role, "confidence": confidence,
            "viewing_assumption": viewing,
            "caregiver_scaffolding": scaffolding
        })

    if bands and primary_count != 1:
        errors.append(f"exactly one PRIMARY age band required; found {primary_count}")
    if not bands:
        warnings.append("no intended age band proposed; age selection remains open")

    safeguards = profile.get("child_research_safeguards", {})
    if profile.get("uses_child_testing") is True:
        if not isinstance(safeguards, dict) or not all(
            safeguards.get(k) is True
            for k in ("guardian_consent", "child_safeguarding", "data_minimization")
        ):
            errors.append("child testing requires guardian consent, safeguarding and data minimization")

    status = "NEEDS_HUMAN_REVIEW" if errors else (
        "NEEDS_RESEARCH" if warnings else "READY_FOR_APPROVAL"
    )
    return {
        "engine_id": "DEV-DACE-004",
        "engine_version": "1.0.0",
        "age_bands": normalized,
        "errors": errors,
        "warnings": warnings,
        "status": status,
        "requires_human_approval": True
    }
