"""Compatibility adapter for the canonical root WTIE runtime.

The repository-root work_type_intelligence_engine.py owns classification,
evidence, conflict handling and impact analysis. This module preserves the
GENESIS/wtie package's historical call shape without maintaining a second
classification implementation.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
if str(_REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPOSITORY_ROOT))

from work_type_intelligence_engine import (  # noqa: E402
    WTIEError,
    impact_analysis,
    work_type_intelligence_engine as _canonical_engine,
)


def work_type_intelligence_engine(brief: dict[str, Any]) -> dict[str, Any]:
    """Adapt the legacy GENESIS/wtie input/output contract to canonical WTIE."""
    if not isinstance(brief, dict):
        raise TypeError("brief must be a dictionary")

    canonical_brief = {
        key: brief.get(key, default)
        for key, default in (
            ("work_form", "UNKNOWN"),
            ("purpose", "UNKNOWN"),
            ("narrative", "UNKNOWN"),
            ("medium", "UNKNOWN"),
            ("distribution", "UNKNOWN"),
            ("deliverables", ["MAIN_RELEASE"]),
        )
    }

    units = brief.get("units", [])
    if not isinstance(units, (list, tuple)):
        raise TypeError("units must be a list or tuple")
    if units:
        normalized_units = [str(unit).strip().upper().replace("-", "_").replace(" ", "_")
                            for unit in units]
        if "PROJECT" not in normalized_units:
            normalized_units.insert(0, "PROJECT")
        canonical_brief["production_units"] = normalized_units
    elif brief.get("seasonal") is True and canonical_brief["work_form"] == "SERIES":
        canonical_brief["seasonal"] = True

    try:
        result = _canonical_engine(canonical_brief)
    except WTIEError as exc:
        return {
            "engine_id": "DEV-WTIE-001",
            "engine_version": "1.0.0",
            "profile": {},
            "units_declared": list(units),
            "hierarchy": [],
            "deliverables": canonical_brief["deliverables"],
            "production_branches": [],
            "errors": [str(exc)],
            "critical_unknowns": [],
            "status": "NEEDS_HUMAN_REVIEW",
            "requires_human_approval": True,
        }

    conflicts = result["conflicts"]
    errors = []
    for conflict in conflicts:
        message = conflict.get("message", conflict.get("code", "classification conflict"))
        if conflict.get("code") == "EPISODE_WITHOUT_PARENT_WORK":
            message = "EPISODE requires a parent SERIES, ANTHOLOGY or SPECIAL."
        errors.append(message)

    # Preserve the historical GENESIS adapter vocabulary while the canonical
    # runtime retains its richer branch objects and stable branch identities.
    branch_aliases = {
        "learning_design": "LEARNING_OBJECTIVES_AND_EDUCATIONAL_QA",
        "deliverable_packaging": "DERIVATIVE_DELIVERABLE_QA",
    }
    branches = [
        branch_aliases.get(item["branch"], item["branch"])
        for item in result["production_branches"]
    ]
    return {
        "engine_id": result["engine_id"],
        "engine_version": "1.0.0",
        "profile": result["classification"],
        "units_declared": list(units),
        "hierarchy": result["hierarchy"],
        "deliverables": result["classification"]["deliverables"],
        "production_branches": branches,
        "errors": errors,
        "critical_unknowns": result["critical_unknowns"],
        "status": result["status"],
        "requires_human_approval": True,
        "canonical_schema": result["schema"],
        "canonical_conflicts": conflicts,
    }


def reclassification_impact(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    """Delegate impact analysis to canonical WTIE without mutating snapshots."""
    if not isinstance(old, dict) or not isinstance(new, dict):
        raise TypeError("old and new profiles must be dictionaries")

    def canonical_snapshot(snapshot: dict[str, Any]) -> dict[str, Any]:
        profile = snapshot.get("profile", {})
        return {
            "classification": profile,
            "hierarchy": snapshot.get("hierarchy", []),
            "required_artifacts": snapshot.get("required_artifacts", []),
            "production_branches": [
                {"branch": name} for name in snapshot.get("production_branches", [])
            ],
            "status": snapshot.get("status", "UNKNOWN"),
            "output_records": [],
        }

    impact = impact_analysis(canonical_snapshot(old), canonical_snapshot(new))
    return {
        "changed_dimensions": impact["changed_dimensions"],
        "impact_areas": impact["affected_domains"],
        "requires_review": impact["approval_required"],
        "history_policy": "append_new_version_never_overwrite_approved_profile",
        "canonical_impact": impact,
    }
