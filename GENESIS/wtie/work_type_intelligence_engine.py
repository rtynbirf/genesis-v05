"""Work Type Intelligence Engine (WTIE), GENESIS DEV-WTIE-001.

Normalizes work-form choices into orthogonal facets. It deliberately avoids
forcing heterogeneous labels (feature/short/episode/educational/ad) into one enum.
Standard library only; no external inference or fabricated defaults.
"""
from __future__ import annotations

ALLOWED = {
    "narrative_structure": {"STANDALONE", "EPISODIC", "SERIAL_ARC", "ANTHOLOGY", "NON_NARRATIVE", "UNKNOWN"},
    "scale": {"FEATURE", "SHORT", "MICRO", "MODULAR", "UNKNOWN"},
    "unit_role": {"SERIES", "SEASON", "EPISODE", "SPECIAL", "STANDALONE_WORK", "SEGMENT", "UNKNOWN"},
}
LIST_FIELDS = {"content_modes", "intent_modes", "delivery_targets"}
KNOWN_CONTENT = {"ANIMATION", "LIVE_ACTION", "MOTION_GRAPHICS", "MIXED_MEDIA", "INTERACTIVE", "AUDIO_ONLY", "UNKNOWN"}
KNOWN_INTENTS = {"ENTERTAINMENT", "EDUCATION", "INFORMATION", "ADVERTISING", "ART", "TRAINING", "OTHER", "UNKNOWN"}


def _token(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def validate_work_form(profile: dict) -> dict:
    if not isinstance(profile, dict):
        raise TypeError("profile must be a dictionary")
    errors, warnings = [], []
    facets = {}
    for field, allowed in ALLOWED.items():
        value = _token(profile.get(field))
        facets[field] = value
        if value not in allowed:
            errors.append(f"{field}: unsupported value {value}")
    for field in LIST_FIELDS:
        raw = profile.get(field, [])
        if not isinstance(raw, list):
            errors.append(f"{field}: must be a list")
            raw = []
        values = sorted({_token(v) for v in raw if isinstance(v, str) and v.strip()})
        if len(values) != len(raw):
            warnings.append(f"{field}: blank, duplicate or non-string entries were ignored")
        facets[field] = values
    unknown_content = set(facets["content_modes"]) - KNOWN_CONTENT
    unknown_intents = set(facets["intent_modes"]) - KNOWN_INTENTS
    if unknown_content:
        errors.append("content_modes: unsupported values " + ", ".join(sorted(unknown_content)))
    if unknown_intents:
        errors.append("intent_modes: unsupported values " + ", ".join(sorted(unknown_intents)))

    # Explicitly prevent accidental cross-dimensional inference.
    if facets["unit_role"] == "EPISODE" and facets["narrative_structure"] == "STANDALONE":
        warnings.append("episode + standalone may be valid for an anthology/special; confirm relationship")
    if facets["scale"] == "FEATURE" and facets["unit_role"] == "EPISODE":
        warnings.append("feature-scale episode is unusual but not prohibited; retain as an alternative if intentional")
    if not facets["content_modes"]:
        warnings.append("content_modes is UNKNOWN: no production medium was supplied")
    if not facets["intent_modes"]:
        warnings.append("intent_modes is UNKNOWN: do not infer purpose from format")

    runtime = profile.get("runtime")
    if runtime is not None and (not isinstance(runtime, (int, float)) or runtime <= 0):
        errors.append("runtime must be a positive number of seconds or null")
    if runtime is not None and isinstance(runtime, bool):
        errors.append("runtime must be numeric, not boolean")

    alternatives = profile.get("alternatives", [])
    if not isinstance(alternatives, list):
        errors.append("alternatives must be a list")
        alternatives = []
    approval = _token(profile.get("approval_status", "PROPOSED"))
    if approval not in {"PROPOSED", "APPROVED", "DEFERRED"}:
        errors.append("approval_status must be PROPOSED, APPROVED or DEFERRED")
    if approval == "APPROVED" and not str(profile.get("approved_by", "")).strip():
        errors.append("approved profile requires approved_by")
    if approval == "APPROVED" and not str(profile.get("decision_rationale", "")).strip():
        errors.append("approved profile requires decision_rationale")

    return {
        "engine_id": "DEV-WTIE-001-INTAKE",
        "engine_version": "1.1.1",
        "profile_id": str(profile.get("profile_id", "WORK-FORM-PROFILE")),
        "facets": facets,
        "runtime": runtime,
        "alternatives": alternatives,
        "approval_status": approval,
        "errors": errors,
        "warnings": warnings,
        "status": "INVALID" if errors else ("APPROVED" if approval == "APPROVED" else "READY_FOR_REVIEW"),
        "requires_human_approval": approval != "APPROVED",
        "provenance": profile.get("provenance", {}),
    }
