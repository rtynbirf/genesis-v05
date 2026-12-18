"""Primary Purpose Intelligence Engine (PPIE), GENESIS DEV-PPIE-002.

Validates an explicitly authored purpose/objective register. It does not infer
intent, fabricate targets, or reduce qualitative artistic goals to vanity KPIs.
Standard library only.
"""
from __future__ import annotations

ALLOWED_PRIORITIES = {"PRIMARY", "SECONDARY", "GUARDRAIL"}
ALLOWED_LEVELS = {"WORK_OUTPUT", "AUDIENCE_EXPERIENCE",
                  "AUDIENCE_OUTCOME", "DOWNSTREAM_ACTION"}
ALLOWED_EVIDENCE = {"QUALITATIVE", "QUANTITATIVE", "MIXED", "UNKNOWN"}
ALLOWED_ATTRIBUTION = {"DIRECT", "CONTRIBUTORY", "WEAK", "UNKNOWN"}
VANITY_ONLY = {"VIEWS", "IMPRESSIONS", "LIKES", "FOLLOWERS"}


def _norm(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def validate_purpose_charter(charter: dict) -> dict:
    if not isinstance(charter, dict):
        raise TypeError("charter must be a dictionary")
    objectives = charter.get("objectives", [])
    errors, warnings = [], []
    if not isinstance(objectives, list):
        raise TypeError("objectives must be a list")

    ids = set()
    primaries = []
    normalized = []
    objective_records = {}
    for index, obj in enumerate(objectives):
        if not isinstance(obj, dict):
            errors.append(f"objective[{index}] must be an object")
            continue
        oid = str(obj.get("objective_id", "")).strip()
        if not oid:
            errors.append(f"objective[{index}] missing objective_id")
        elif oid in ids:
            errors.append(f"duplicate objective_id: {oid}")
        ids.add(oid)

        priority = _norm(obj.get("priority"))
        level = _norm(obj.get("level"))
        evidence = _norm(obj.get("evidence_type"))
        attribution = _norm(obj.get("attribution"))
        if priority not in ALLOWED_PRIORITIES:
            errors.append(f"{oid}: invalid priority {priority}")
        if level not in ALLOWED_LEVELS:
            errors.append(f"{oid}: invalid level {level}")
        if evidence not in ALLOWED_EVIDENCE:
            errors.append(f"{oid}: invalid evidence_type {evidence}")
        if attribution not in ALLOWED_ATTRIBUTION:
            errors.append(f"{oid}: invalid attribution {attribution}")
        if priority == "PRIMARY":
            primaries.append(oid)

        statement = str(obj.get("statement", "")).strip()
        original_wording = str(obj.get("original_wording", "")).strip()
        if not statement:
            errors.append(f"{oid}: missing objective statement")
        if not original_wording:
            errors.append(f"{oid}: missing original_wording for traceability")

        conflicts = obj.get("conflicts_with", [])
        if not isinstance(conflicts, list) or any(
            not isinstance(ref, str) or not ref.strip() for ref in conflicts
        ):
            errors.append(f"{oid}: conflicts_with must be a list of objective IDs")
            conflicts = []
        if oid:
            objective_records[oid] = {
                "conflicts_with": conflicts,
                "conflict_rationale": str(obj.get("conflict_rationale", "")).strip(),
            }
        if conflicts and not str(obj.get("conflict_rationale", "")).strip():
            errors.append(f"{oid}: declared goal conflicts require conflict_rationale")

        criteria = str(obj.get("success_criteria", "")).strip()
        method = str(obj.get("measurement_method", "")).strip()
        raw_metrics = obj.get("metrics", [])
        if not isinstance(raw_metrics, list):
            errors.append(f"{oid}: metrics must be a list")
            raw_metrics = []
        if any(not isinstance(metric, str) or not metric.strip()
               for metric in raw_metrics):
            errors.append(f"{oid}: metrics entries must be non-empty strings")
        metrics = {_norm(x) for x in raw_metrics if isinstance(x, str)}
        if not criteria:
            errors.append(f"{oid}: missing success_criteria")
        if evidence in {"QUANTITATIVE", "MIXED"} and not method:
            errors.append(f"{oid}: quantitative/mixed evidence requires measurement_method")
        if metrics and metrics <= VANITY_ONLY and level in {
            "AUDIENCE_EXPERIENCE", "AUDIENCE_OUTCOME", "DOWNSTREAM_ACTION"
        }:
            warnings.append(f"{oid}: vanity metrics cannot be sole audience-impact evidence")
        if attribution in {"WEAK", "UNKNOWN"} and obj.get("claims_causation") is True:
            errors.append(f"{oid}: causal claim exceeds attribution strength")

        normalized.append({
            **obj, "priority": priority, "level": level,
            "original_wording": original_wording,
            "evidence_type": evidence, "attribution": attribution,
            "baseline": obj.get("baseline"),
            "target": obj.get("target"),
            "time_window": obj.get("time_window"),
        })

    for oid, record in objective_records.items():
        for conflict_id in record["conflicts_with"]:
            if conflict_id not in ids:
                errors.append(f"{oid}: conflicts_with references unknown objective {conflict_id}")
            elif conflict_id == oid:
                errors.append(f"{oid}: objective cannot conflict with itself")

    if len(primaries) != 1:
        errors.append(f"exactly one PRIMARY objective required; found {len(primaries)}")

    if charter.get("purpose_domain") == "EDUCATION" and not charter.get(
        "learning_objectives_handoff", False
    ):
        warnings.append("educational purpose must hand off detailed learning objectives to item 11")

    status = "NEEDS_HUMAN_REVIEW" if errors else "READY_FOR_APPROVAL"
    return {
        "engine_id": "DEV-PPIE-002",
        "engine_version": "1.0.0",
        "objectives": normalized,
        "primary_objective_ids": primaries,
        "errors": errors,
        "warnings": warnings,
        "status": status,
        "requires_human_approval": True,
    }
