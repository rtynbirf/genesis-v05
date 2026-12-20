"""GEN-PROD-069: formal concept approval and controlled decision record."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-069"
REQUIRED_REVIEWS = ("creative", "production", "legal", "finance")
REQUIRED_GATES = ("concept_package_complete", "selection_decision_recorded",
                  "risks_and_open_questions_resolved_or_accepted",
                  "rights_status_documented", "budget_and_schedule_basis_documented")

def approve_concept(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for key in ("project_id", "concept_id", "concept_package_ref", "package_version",
                "approval_round_id", "prepared_on", "chair_id"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"{key} is required")
    members = data.get("approver_ids")
    if not isinstance(members, list) or not members or any(not isinstance(x, str) or not x.strip() for x in members):
        errors.append("approver_ids must be a non-empty list"); members = []
    if len(set(members)) != len(members): errors.append("approver_ids must be unique")
    if data.get("chair_id") not in members: errors.append("chair_id must be an approver")
    reviews = data.get("reviews")
    if not isinstance(reviews, dict): errors.append("reviews must be an object"); reviews = {}
    for role in REQUIRED_REVIEWS:
        r = reviews.get(role)
        if not isinstance(r, dict):
            errors.append(f"reviews.{role} is required"); continue
        if r.get("reviewer_id") not in members: errors.append(f"reviews.{role}.reviewer_id must be an approver")
        if r.get("status") not in {"approved", "revise", "rejected", "not_required"}:
            errors.append(f"reviews.{role}.status is invalid")
        if not isinstance(r.get("decision_ref"), str) or not r["decision_ref"].strip():
            errors.append(f"reviews.{role}.decision_ref is required")
        if r.get("status") == "not_required" and (not isinstance(r.get("waiver_ref"), str) or not r["waiver_ref"].strip()):
            errors.append(f"reviews.{role}.waiver_ref is required for not_required")
        if r.get("status") == "revise": warnings.append(f"{role} review requests revision")
        if r.get("status") == "rejected": warnings.append(f"{role} review rejected the concept")
    gates = data.get("gates")
    if not isinstance(gates, dict): errors.append("gates must be an object"); gates = {}
    for key in REQUIRED_GATES:
        if gates.get(key) not in {"pass", "fail", "not_assessed"}:
            errors.append(f"gates.{key} must be pass, fail or not_assessed")
    decision = data.get("decision")
    if not isinstance(decision, dict): errors.append("decision must be an object"); decision = {}
    outcome = decision.get("outcome")
    if outcome not in {"approve", "conditional_approve", "revise", "reject", None}:
        errors.append("decision.outcome is invalid")
    if outcome and decision.get("decided_by") not in members: errors.append("decision.decided_by must be an approver")
    if outcome and (not isinstance(decision.get("decision_ref"), str) or not decision["decision_ref"].strip()):
        errors.append("decision.decision_ref is required")
    conditions = decision.get("conditions", [])
    if not isinstance(conditions, list) or any(not isinstance(x, str) or not x.strip() for x in conditions):
        errors.append("decision.conditions must be a list of non-empty strings")
    review_ready = all(isinstance(reviews.get(k), dict) and reviews[k].get("status") in {"approved", "not_required"} for k in REQUIRED_REVIEWS)
    gates_pass = all(gates.get(k) == "pass" for k in REQUIRED_GATES)
    if not review_ready: warnings.append("one or more required discipline reviews are outstanding or adverse")
    if not gates_pass: warnings.append("one or more approval gates are not passed")
    if outcome == "conditional_approve" and not conditions: errors.append("conditional approval requires at least one condition")
    if outcome == "approve" and conditions: warnings.append("conditions supplied with unconditional approval")
    ready = not errors and review_ready and gates_pass
    status = "NEEDS_INPUT" if errors else "APPROVED" if ready and outcome == "approve" else "CONDITIONALLY_APPROVED" if ready and outcome == "conditional_approve" else "REVISION_REQUIRED" if outcome == "revise" else "REJECTED" if outcome == "reject" else "AWAITING_APPROVAL" if ready else "IN_DEVELOPMENT"
    result = {"item_id": ITEM_ID, "project_id": data.get("project_id"), "concept_id": data.get("concept_id"),
              "concept_package_ref": data.get("concept_package_ref"), "package_version": data.get("package_version"),
              "approval_round_id": data.get("approval_round_id"), "reviews": reviews, "gates": gates,
              "decision": decision, "status": status, "errors": errors, "warnings": warnings}
    result["approval_sha256"] = hashlib.sha256(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return approve_concept(data)
