"""Deterministic Work Type Intelligence Engine (WTIE), GENESIS DEV-WTIE-001.

This first executable slice validates and structures an explicitly supplied
classification profile. It deliberately does not guess missing project facts.
Python standard library only.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

DIMENSIONS = {
    "work_form": {"FEATURE", "SHORT_FILM", "SERIES", "SPECIAL",
                  "STANDALONE_VIDEO", "ANTHOLOGY", "INTERACTIVE_WORK",
                  "OTHER", "UNKNOWN"},
    "purpose": {"ENTERTAINMENT", "EDUCATION", "EDUTAINMENT",
                "DOCUMENTARY", "ADVERTISING", "INFORMATIONAL",
                "ARTISTIC", "EXPERIMENTAL", "OTHER", "UNKNOWN"},
    "narrative": {"LINEAR", "EPISODIC", "SERIALIZED", "ANTHOLOGICAL",
                  "NONLINEAR", "NON_NARRATIVE", "HYBRID", "UNKNOWN"},
    "medium": {"2D", "3D", "STOP_MOTION", "TRADITIONAL_ANIMATION",
               "MOTION_GRAPHICS", "HYBRID_ANIMATION",
               "LIVE_ACTION_ANIMATION_MIX", "OTHER", "UNKNOWN"},
    "distribution": {"CINEMA", "TELEVISION", "STREAMING", "WEB",
                     "SOCIAL_MEDIA", "EDUCATIONAL_PLATFORM",
                     "INTERACTIVE_PLATFORM", "INTERNAL", "OTHER", "UNKNOWN"},
}
OPTIONAL_UNITS = {"SEASON", "EPISODE", "SPECIAL", "SEQUENCE", "SCENE", "SHOT"}
DELIVERABLES = {"MAIN_RELEASE", "TRAILER", "TEASER", "PROMO", "SHORT_CUT",
                "VERTICAL_CUT", "LOCALIZED_VERSION", "ACCESSIBILITY_VERSION", "OTHER"}


def _token(value: Any) -> str:
    return str(value).strip().upper().replace("-", "_").replace(" ", "_")


def _normalize_set(value: Any, allowed: set[str], field: str, errors: list[str]):
    values = value if isinstance(value, (list, tuple, set)) else [value]
    result = []
    for item in values:
        token = _token(item)
        if token not in allowed:
            errors.append(f"{field}: unsupported value {item!r}")
        elif token not in result:
            result.append(token)
    return result or ["UNKNOWN"]


def work_type_intelligence_engine(brief: dict[str, Any]) -> dict[str, Any]:
    """Validate a declared profile and derive hierarchy/production branches.

    Expected keys: work_form, purpose, narrative, units, deliverables,
    medium, distribution. Unknown values stay UNKNOWN; no NLP guesses.
    """
    if not isinstance(brief, dict):
        raise TypeError("brief must be a dictionary")
    errors: list[str] = []
    profile = {}
    for field, allowed in DIMENSIONS.items():
        profile[field] = _normalize_set(brief.get(field, "UNKNOWN"),
                                        allowed, field, errors)
    units = [_token(x) for x in brief.get("units", [])]
    for unit in units:
        if unit not in OPTIONAL_UNITS | {"PROJECT"}:
            errors.append(f"units: unsupported value {unit!r}")
    units = list(dict.fromkeys(units))
    deliverables = _normalize_set(
        brief.get("deliverables", ["MAIN_RELEASE"]), DELIVERABLES,
        "deliverables", errors
    )

    forms = set(profile["work_form"])
    narratives = set(profile["narrative"])
    if "EPISODE" in units and not (
        "SERIES" in forms or "ANTHOLOGY" in forms or "EPISODIC" in narratives
    ):
        errors.append("EPISODE requires SERIES, ANTHOLOGY, or EPISODIC context")
    if "SEASON" in units and "SERIES" not in forms:
        errors.append("SEASON is only valid for SERIES")
    if "SERIES" in forms and "EPISODIC" not in narratives | {"UNKNOWN"}:
        errors.append("SERIES normally requires EPISODIC or UNKNOWN narrative")
    if "FEATURE" in forms and "EPISODE" in units:
        errors.append("FEATURE cannot contain EPISODE as a default hierarchy unit")

    # Preserve the declared unit order only after normalizing the applicable
    # parent structure; do not manufacture seasons/episodes for a feature.
    hierarchy = ["PROJECT"]
    if "SERIES" in forms:
        for unit in ("SEASON", "EPISODE", "SEQUENCE", "SCENE", "SHOT"):
            if unit in units:
                hierarchy.append(unit)
    elif "ANTHOLOGY" in forms:
        for unit in ("SPECIAL", "SEQUENCE", "SCENE", "SHOT"):
            if unit in units:
                hierarchy.append(unit)
    else:
        for unit in ("SEQUENCE", "SCENE", "SHOT"):
            if unit in units:
                hierarchy.append(unit)

    branches = ["PROJECT_SETUP", "CLASSIFICATION_REVIEW"]
    if "SERIES" in forms or "ANTHOLOGY" in forms:
        branches += ["SERIES_OR_COLLECTION_BIBLE", "EPISODE_TRACKING"]
    if "FEATURE" in forms or "SHORT_FILM" in forms:
        branches += ["SINGLE_WORK_STORY_DEVELOPMENT"]
    if "EDUCATION" in profile["purpose"] or "EDUTAINMENT" in profile["purpose"]:
        branches += ["LEARNING_OBJECTIVES_AND_EDUCATIONAL_QA"]
    if "ADVERTISING" in profile["purpose"]:
        branches += ["BRAND_AND_CAMPAIGN_APPROVAL"]
    if profile["medium"][0] != "UNKNOWN":
        branches += ["MEDIUM_SPECIFIC_PIPELINE"]
    if any(x in deliverables for x in ("TRAILER", "TEASER", "PROMO",
                                        "SHORT_CUT", "VERTICAL_CUT")):
        branches += ["DERIVATIVE_DELIVERABLE_QA"]
    if profile["distribution"][0] != "UNKNOWN":
        branches += ["DISTRIBUTION_AND_PLATFORM_QA"]

    critical_unknowns = [
        key for key in ("work_form", "purpose", "medium")
        if "UNKNOWN" in profile[key]
    ]
    status = "NEEDS_HUMAN_REVIEW" if errors or critical_unknowns else "READY_FOR_APPROVAL"
    return {
        "engine_id": "DEV-WTIE-001",
        "engine_version": "1.0.0",
        "profile": profile,
        "units_declared": units,
        "hierarchy": hierarchy,
        "deliverables": deliverables,
        "production_branches": list(dict.fromkeys(branches)),
        "errors": errors,
        "critical_unknowns": critical_unknowns,
        "status": status,
        "requires_human_approval": True,
    }


def reclassification_impact(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    """Return changed dimensions; callers must preserve both source versions."""
    old_profile = old.get("profile", {})
    new_profile = new.get("profile", {})
    changed = sorted(
        key for key in set(old_profile) | set(new_profile)
        if old_profile.get(key) != new_profile.get(key)
    )
    return {
        "changed_dimensions": changed,
        "impact_areas": [
            "production_hierarchy", "story_and_bible_requirements",
            "assets_and_continuity", "schedule_and_budget",
            "staffing_and_pipeline", "deliverables_and_quality_gates",
        ] if changed else [],
        "requires_review": bool(changed),
        "history_policy": "append_new_version_never_overwrite_approved_profile",
    }
