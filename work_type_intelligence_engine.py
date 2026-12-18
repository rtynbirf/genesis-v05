#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS WTIE v1.0 — deterministic, evidence-aware work classification.

stdlib only. The engine proposes a profile; it never approves or mutates a
previous approved profile. Natural-language/LLM extraction is deliberately
outside this deterministic core and must supply structured candidate fields.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

SCHEMA = "GENESIS-WTIE-1.0"
DIMENSIONS = {
    "work_form": {"FEATURE", "SHORT_FILM", "SERIES", "SPECIAL",
                  "STANDALONE_VIDEO", "ANTHOLOGY", "INTERACTIVE_WORK", "OTHER", "UNKNOWN"},
    "purpose": {"ENTERTAINMENT", "EDUCATION", "EDUTAINMENT", "DOCUMENTARY",
                "ADVERTISING", "INFORMATIONAL", "ARTISTIC", "EXPERIMENTAL", "OTHER", "UNKNOWN"},
    "narrative": {"LINEAR", "EPISODIC", "SERIALIZED", "ANTHOLOGICAL",
                  "NONLINEAR", "NON_NARRATIVE", "HYBRID", "UNKNOWN"},
    "medium": {"2D", "3D", "STOP_MOTION", "TRADITIONAL_ANIMATION", "MOTION_GRAPHICS",
               "HYBRID_ANIMATION", "LIVE_ACTION_ANIMATION_MIX", "OTHER", "UNKNOWN"},
    "distribution": {"CINEMA", "TELEVISION", "STREAMING", "WEB", "SOCIAL_MEDIA",
                     "EDUCATIONAL_PLATFORM", "INTERACTIVE_PLATFORM", "INTERNAL", "OTHER", "UNKNOWN"},
    "deliverables": {"MAIN_RELEASE", "TRAILER", "TEASER", "PROMO", "SHORT_CUT",
                     "VERTICAL_CUT", "LOCALIZED_VERSION", "ACCESSIBILITY_VERSION", "OTHER"},
}
MULTI_VALUE = {"purpose", "medium", "distribution", "deliverables"}
CRITICAL = {"work_form", "purpose", "narrative"}
HIERARCHY_NODES = {"PROJECT", "SEASON", "EPISODE", "SPECIAL", "SEQUENCE", "SCENE", "SHOT"}
HIERARCHY_ORDER = {"PROJECT": 0, "SEASON": 1, "EPISODE": 2, "SPECIAL": 2,
                   "SEQUENCE": 3, "SCENE": 4, "SHOT": 5}


class WTIEError(ValueError):
    """Invalid or structurally inconsistent WTIE input."""


def _values(value: Any, dimension: str) -> list[str]:
    values = value if isinstance(value, (list, tuple, set)) else [value]
    if isinstance(values, set):
        values = sorted(values)
    if not values and dimension not in MULTI_VALUE:
        raise WTIEError(f"{dimension}: at least one value is required")
    if not values and dimension in MULTI_VALUE:
        return ["UNKNOWN"] if dimension != "deliverables" else []
    normalized = []
    for item in values:
        if not isinstance(item, str):
            raise WTIEError(f"{dimension}: values must be strings")
        item = item.strip().upper().replace("-", "_").replace(" ", "_")
        if item not in DIMENSIONS[dimension]:
            raise WTIEError(f"{dimension}: unsupported value {item!r}")
        if item not in normalized:
            normalized.append(item)
    return normalized


def _evidence_for(evidence: dict, dimension: str) -> list[dict]:
    raw = evidence.get(dimension, [])
    if isinstance(raw, dict):
        raw = [raw]
    if not isinstance(raw, list):
        raise WTIEError(f"evidence.{dimension} must be a list or object")
    result = []
    for item in raw:
        if not isinstance(item, dict):
            raise WTIEError(f"evidence.{dimension} entries must be objects")
        if not item.get("source"):
            raise WTIEError(f"evidence.{dimension}: each evidence item needs source")
        result.append(deepcopy(item))
    return result


def _hierarchy(work_form: str, narrative: list[str], brief: dict) -> list[str]:
    units = brief.get("production_units")
    if units is not None:
        if not isinstance(units, list) or not units:
            raise WTIEError("production_units must be a non-empty list when supplied")
        nodes = [str(x).strip().upper() for x in units]
        if any(x not in HIERARCHY_NODES for x in nodes):
            raise WTIEError("production_units contains an unsupported hierarchy node")
        if nodes[0] != "PROJECT" or len(nodes) != len(set(nodes)):
            raise WTIEError("hierarchy must start with PROJECT and contain no duplicate nodes")
        order = [HIERARCHY_ORDER[x] for x in nodes]
        if order != sorted(order):
            raise WTIEError("hierarchy nodes must follow parent-to-child production order")
        # Keep invalid-but-representable structures so validation can return a
        # structured conflict instead of aborting before the caller sees it.
        if "SEASON" in nodes and work_form != "SERIES":
            raise WTIEError("SEASON is only valid for SERIES")
        return nodes

    if work_form == "SERIES":
        nodes = ["PROJECT"]
        if brief.get("seasonal") is True:
            nodes.append("SEASON")
        nodes.extend(["EPISODE", "SEQUENCE", "SCENE", "SHOT"])
        return nodes
    if work_form == "ANTHOLOGY" or "ANTHOLOGICAL" in narrative:
        return ["PROJECT", "SPECIAL", "SEQUENCE", "SCENE", "SHOT"]
    if work_form == "SPECIAL":
        return ["PROJECT", "SPECIAL", "SEQUENCE", "SCENE", "SHOT"]
    if work_form == "INTERACTIVE_WORK":
        return ["PROJECT", "SCENE"]
    return ["PROJECT", "SEQUENCE", "SCENE", "SHOT"]


def _production_branches(profile: dict, hierarchy: list[str]) -> list[dict]:
    branches = [{"branch": "core_work", "units": hierarchy, "trigger": "always"}]
    if profile["work_form"][0] == "SERIES":
        branches.append({"branch": "series_continuity", "trigger": "SERIES",
                         "artifacts": ["SERIES_BIBLE", "EPISODE_OUTLINES", "CHARACTER_ARCS"]})
    if "EDUCATION" in profile["purpose"] or "EDUTAINMENT" in profile["purpose"]:
        branches.append({"branch": "learning_design", "trigger": "EDUCATION_OR_EDUTAINMENT",
                         "artifacts": ["LEARNING_OBJECTIVES", "LEARNING_REVIEW"]})
    if "ADVERTISING" in profile["purpose"]:
        branches.append({"branch": "campaign_delivery", "trigger": "ADVERTISING",
                         "artifacts": ["CAMPAIGN_BRIEF", "BRAND_APPROVAL"]})
    if profile["deliverables"]:
        branches.append({"branch": "deliverable_packaging", "trigger": "DECLARED_DELIVERABLES",
                         "deliverables": profile["deliverables"]})
    if "UNKNOWN" in profile["medium"] or "UNKNOWN" in profile["distribution"]:
        branches.append({"branch": "technical_delivery_unresolved", "trigger": "UNKNOWN_TECHNICAL_DIMENSION"})
    return branches


def work_type_intelligence_engine(brief: dict, evidence: dict | None = None) -> dict:
    """Return a deterministic proposal from structured inputs; no silent guessing."""
    if not isinstance(brief, dict):
        raise WTIEError("brief must be an object")
    if evidence is None:
        evidence = {}
    if not isinstance(evidence, dict):
        raise WTIEError("evidence must be an object")

    profile = {}
    evidence_map = {}
    for dimension in DIMENSIONS:
        raw = brief.get(dimension, "UNKNOWN" if dimension != "deliverables" else [])
        profile[dimension] = _values(raw, dimension)
        evidence_map[dimension] = _evidence_for(evidence, dimension)

    confidence = {}
    for dimension, records in evidence_map.items():
        explicit = brief.get("confidence", {}).get(dimension) if isinstance(brief.get("confidence", {}), dict) else None
        if explicit is not None and (isinstance(explicit, bool) or not isinstance(explicit, (int, float)) or not 0 <= explicit <= 1):
            raise WTIEError(f"confidence.{dimension} must be between 0 and 1")
        confidence[dimension] = float(explicit) if explicit is not None else (1.0 if records else 0.0)

    conflicts = []
    # Evidence may carry an explicit normalized candidate value. Preserve
    # disagreement as a reviewable record; never silently choose a source.
    evidence_conflicts = []
    for dimension, records in evidence_map.items():
        declared = profile[dimension]
        for record in records:
            candidate = record.get("value")
            if candidate is None:
                continue
            candidates = _values(candidate, dimension)
            if candidates != declared:
                evidence_conflicts.append({
                    "code": "EVIDENCE_VALUE_DISAGREEMENT",
                    "dimension": dimension,
                    "declared_values": declared,
                    "evidence_values": candidates,
                    "source": record["source"],
                    "timestamp": record.get("timestamp"),
                    "severity": record.get("severity", "HIGH"),
                    "resolution_owner": record.get("resolution_owner"),
                })
    conflicts.extend(evidence_conflicts)
    # Episode is a production unit, not an independent work-form substitute.
    if "EPISODE" in brief.get("production_units", []) and profile["work_form"][0] not in {"SERIES", "ANTHOLOGY", "SPECIAL"}:
        conflicts.append({"code": "EPISODE_WITHOUT_PARENT_WORK", "severity": "HIGH",
                          "message": "EPISODE needs a parent series, anthology or special."})
    if "SERIES" in profile["work_form"] and "NON_NARRATIVE" in profile["narrative"]:
        conflicts.append({"code": "SERIES_NON_NARRATIVE_REVIEW", "severity": "MEDIUM",
                          "message": "A non-narrative series is possible but requires explicit review."})
    if len(profile["work_form"]) > 1:
        conflicts.append({"code": "MULTIPLE_PRIMARY_WORK_FORMS", "severity": "HIGH",
                          "message": "Choose one primary work form; represent hybridization in other dimensions."})

    primary_form = profile["work_form"][0]
    hierarchy = _hierarchy(primary_form, profile["narrative"], brief)
    critical_unknowns = sorted(d for d in CRITICAL if "UNKNOWN" in profile[d])
    status = "NEEDS_HUMAN_REVIEW" if conflicts or critical_unknowns else "READY_FOR_APPROVAL"
    production_branches = _production_branches(profile, hierarchy)
    artifacts = sorted({a for b in production_branches for a in b.get("artifacts", [])})
    risks = []
    if critical_unknowns:
        risks.append({"code": "CRITICAL_CLASSIFICATION_UNKNOWN", "severity": "HIGH",
                      "dimensions": critical_unknowns})
    if evidence_conflicts:
        risks.append({"code": "CONFLICTING_CLASSIFICATION_EVIDENCE", "severity": "HIGH",
                      "count": len(evidence_conflicts)})
    if "UNKNOWN" in profile["medium"] or "UNKNOWN" in profile["distribution"]:
        risks.append({"code": "TECHNICAL_DELIVERY_UNRESOLVED", "severity": "MEDIUM"})
    generated_at = datetime.now(timezone.utc).isoformat()
    output_statuses = {
        "WORK_TYPE_PROFILE": "PROPOSED",
        "PRODUCTION_HIERARCHY": "DERIVED",
        "PRODUCTION_BRANCH_MATRIX": "DERIVED",
        "DELIVERABLE_MANIFEST": "DERIVED",
        "CLASSIFICATION_EVIDENCE_RECORD": "RECORDED",
        "CLASSIFICATION_DECISION_RECORD": "PENDING_HUMAN_APPROVAL",
        "PROFILE_VALIDATION_REPORT": "GENERATED",
    }
    output_records = [{
        "record_type": kind,
        "stable_id": f"WTIE-{kind}-V1",
        "version": "1.0",
        "status": status,
        "owner": None,
        "approver": None,
        "evidence_refs": sorted({r["source"] for records in evidence_map.values() for r in records}),
        "created_at": generated_at,
        "change_history": [],
    } for kind, status in output_statuses.items()]
    return {
        "schema": SCHEMA,
        "engine_id": "DEV-WTIE-001",
        "classification": profile,
        "confidence": confidence,
        "evidence": evidence_map,
        "hierarchy": hierarchy,
        "production_branches": production_branches,
        "required_artifacts": artifacts,
        "conflicts": conflicts,
        "risks": risks,
        "output_records": output_records,
        "critical_unknowns": critical_unknowns,
        "status": status,  # proposal only; never APPROVED
    }


def impact_analysis(previous: dict, proposed: dict) -> dict:
    """Compare two WTIE proposals without mutating either approved snapshot."""
    if not isinstance(previous, dict) or not isinstance(proposed, dict):
        raise WTIEError("previous and proposed profiles must be objects")
    old = previous.get("classification", {})
    new = proposed.get("classification", {})
    if not isinstance(old, dict) or not isinstance(new, dict):
        raise WTIEError("both profiles must contain classification objects")
    changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    old_hierarchy, new_hierarchy = previous.get("hierarchy", []), proposed.get("hierarchy", [])
    affected = []
    impact_map = {
        "work_form": ["story_structure", "production_hierarchy", "schedule", "budget", "staffing"],
        "purpose": ["creative_brief", "review_gates", "compliance", "deliverables"],
        "narrative": ["story_structure", "episode_breakdown", "continuity"],
        "medium": ["pipeline", "assets", "rendering", "staffing", "schedule"],
        "distribution": ["delivery_specs", "quality_control", "localization"],
        "deliverables": ["editorial_versions", "conform", "quality_control"],
    }
    for dimension in changed:
        affected.extend(impact_map.get(dimension, []))
    if old_hierarchy != new_hierarchy:
        affected.extend(["production_units", "shot_tracking", "asset_assignments"])

    old_artifacts = set(previous.get("required_artifacts", []))
    new_artifacts = set(proposed.get("required_artifacts", []))
    added_artifacts = sorted(new_artifacts - old_artifacts)
    removed_artifacts = sorted(old_artifacts - new_artifacts)

    def branch_key(branch: dict) -> str:
        return str(branch.get("branch", branch.get("name", "")))

    old_branches = {branch_key(b): b for b in previous.get("production_branches", [])}
    new_branches = {branch_key(b): b for b in proposed.get("production_branches", [])}
    added_branches = sorted(set(new_branches) - set(old_branches))
    removed_branches = sorted(set(old_branches) - set(new_branches))
    changed_branches = sorted(
        key for key in set(old_branches) & set(new_branches)
        if old_branches[key] != new_branches[key]
    )
    if added_artifacts or removed_artifacts:
        affected.extend(["artifact_dependencies", "asset_assignments", "schedule", "budget"])
    if added_branches or removed_branches or changed_branches:
        affected.extend(["production_graph", "task_dependencies", "resource_assignments"])

    impact_record = {
        "record_type": "IMPACT_ANALYSIS_REPORT",
        "stable_id": "WTIE-IMPACT-ANALYSIS-V1",
        "version": "1.0",
        "status": "GENERATED",
        "owner": None,
        "approver": None,
        "evidence_refs": sorted({
            ref for snapshot in (previous, proposed)
            for record in snapshot.get("output_records", [])
            for ref in record.get("evidence_refs", [])
        }),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "change_history": [],
    }
    return {
        "schema": SCHEMA,
        "output_record": impact_record,
        "previous_status": previous.get("status", "UNKNOWN"),
        "proposed_status": proposed.get("status", "UNKNOWN"),
        "changed_dimensions": changed,
        "hierarchy_changed": old_hierarchy != new_hierarchy,
        "artifact_delta": {"added": added_artifacts, "removed": removed_artifacts},
        "production_branch_delta": {
            "added": added_branches, "removed": removed_branches,
            "changed": changed_branches,
        },
        "affected_domains": sorted(set(affected)),
        "previous_snapshot": deepcopy(previous),
        "proposed_snapshot": deepcopy(proposed),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "approval_required": True,
        "history_mutated": False,
    }


def approve_profile(proposal: dict, approver: str, decision_id: str) -> dict:
    """Create an approval envelope; input proposal remains unchanged."""
    if not isinstance(proposal, dict):
        raise WTIEError("proposal must be an object")
    if not isinstance(approver, str) or not approver.strip():
        raise WTIEError("approver is required")
    if not isinstance(decision_id, str) or not decision_id.strip():
        raise WTIEError("decision_id is required")
    if proposal.get("status") != "READY_FOR_APPROVAL":
        raise WTIEError("proposal is not ready for approval")
    result = deepcopy(proposal)
    result["status"] = "APPROVED"
    result["decision"] = {"decision_id": decision_id, "approver": approver,
                          "approved_at": datetime.now(timezone.utc).isoformat()}
    return result
