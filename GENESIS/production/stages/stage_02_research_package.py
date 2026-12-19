""""Stage 02 — research intake and evidence-backed Research Package (items 031–050).

The stage records evidence and provenance; it does not mark claims verified merely
because a source was supplied. Rights clearance is explicit and fail-closed.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping


# Exact source item title, required payload key, validation kind.
CONTRACTS = [
    (31, "Исследование темы произведения.", "topic_research", "evidence_list"),
    (32, "Изучение исторического, научного, культурного или художественного контекста.", "context_research", "evidence_list"),
    (33, "Проверка достоверности исходных фактов.", "fact_checks", "fact_check_list"),
    (34, "Изучение целевой аудитории и её особенностей восприятия.", "audience_research", "mapping"),
    (35, "Изучение аналогичных произведений.", "comparable_works", "evidence_list"),
    (36, "Анализ конкурирующих и успешных проектов.", "project_analysis", "evidence_list"),
    (37, "Анализ жанровых и визуальных тенденций.", "trend_analysis", "evidence_list"),
    (38, "Анализ современных технологий производства.", "technology_analysis", "evidence_list"),
    (39, "Сбор визуальных референсов.", "visual_references", "reference_list"),
    (40, "Сбор звуковых и музыкальных референсов.", "audio_references", "reference_list"),
    (41, "Исследование движения, поведения и пластики объектов.", "motion_research", "evidence_list"),
    (42, "Исследование анатомии и биомеханики, если необходимо.", "anatomy_biomechanics", "applicable_research"),
    (43, "Изучение физических явлений, материалов и природных процессов.", "physical_processes", "evidence_list"),
    (44, "Формирование исследовательской базы.", "research_base", "mapping"),
    (45, "Проверка авторских прав на используемые материалы.", "copyright_reviews", "rights_list"),
    (46, "Проверка лицензий на изображения, музыку, шрифты, модели и другие ресурсы.", "license_reviews", "rights_list"),
    (47, "Формирование библиотеки референсов с указанием источников.", "reference_library", "reference_list"),
    (48, "Фиксация подтверждённых фактов и спорных предположений.", "claims_register", "claims_list"),
    (49, "Подготовка Research Package.", "package_metadata", "mapping"),
    (50, "Передача проверенных материалов в творческую разработку.", "handoff", "mapping"),
]


@dataclass(frozen=True)
class ResearchIssue:
    source_number: int
    field: str
    code: str
    message: str


def _nonempty_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _evidence_list(value: Any) -> bool:
    return isinstance(value, list) and all(
        isinstance(item, Mapping)
        and _nonempty_text(item.get("evidence_id"))
        and _nonempty_text(item.get("claim"))
        and _nonempty_text(item.get("source_title"))
        and _nonempty_text(item.get("source_uri"))
        and _nonempty_text(item.get("accessed_at"))
        for item in value
    )


def _reference_list(value: Any) -> bool:
    return isinstance(value, list) and all(
        isinstance(item, Mapping)
        and _nonempty_text(item.get("title"))
        and _nonempty_text(item.get("source_uri"))
        and _nonempty_text(item.get("creator_or_owner"))
        and _nonempty_text(item.get("rights_status"))
        for item in value
    )


def _rights_list(value: Any) -> bool:
    return isinstance(value, list) and all(
        isinstance(item, Mapping)
        and _nonempty_text(item.get("asset_id"))
        and _nonempty_text(item.get("source_uri"))
        and _nonempty_text(item.get("rights_status"))
        and _nonempty_text(item.get("reviewer"))
        and _nonempty_text(item.get("decision_id"))
        for item in value
    )


def _claims_list(value: Any) -> bool:
    allowed = {"verified", "disputed", "assumption", "rejected"}
    return isinstance(value, list) and all(
        isinstance(item, Mapping)
        and _nonempty_text(item.get("claim"))
        and item.get("status") in allowed
        and isinstance(item.get("evidence_ids", []), list)
        for item in value
    )


def _valid(kind: str, value: Any) -> bool:
    if kind == "mapping":
        return isinstance(value, Mapping) and bool(value)
    if kind == "evidence_list":
        return _evidence_list(value)
    if kind == "reference_list":
        return _reference_list(value)
    if kind == "rights_list":
        return _rights_list(value)
    if kind == "claims_list":
        return _claims_list(value)
    if kind == "fact_check_list":
        return isinstance(value, list) and all(
            isinstance(item, Mapping) and _nonempty_text(item.get("claim"))
            and _nonempty_text(item.get("evidence_id"))
            and item.get("result") in {"confirmed", "disputed", "unverified", "rejected"}
            and isinstance(item.get("checked_by"), str) and bool(item["checked_by"].strip())
            for item in value
        )
    if kind == "applicable_research":
        return isinstance(value, Mapping) and (
            (value.get("applicability") == "not_applicable" and _nonempty_text(value.get("reason")))
            or (value.get("applicability") == "applicable" and _evidence_list(value.get("evidence", [])))
        )
    raise ValueError(f"unknown research contract kind: {kind}")


def validate_research_inputs(payload: Mapping[str, Any]) -> list[ResearchIssue]:
    issues: list[ResearchIssue] = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(ResearchIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(ResearchIssue(number, field, "INVALID", f"Invalid research record for source item {number}: {title}"))

    evidence_ids = set()
    for key in ("topic_research", "context_research", "comparable_works",
                "project_analysis", "trend_analysis", "technology_analysis",
                "motion_research", "physical_processes"):
        records = payload.get(key, [])
        if isinstance(records, list):
            for index, record in enumerate(records):
                if isinstance(record, Mapping) and _nonempty_text(record.get("evidence_id")):
                    if record["evidence_id"] in evidence_ids:
                        issues.append(ResearchIssue(31, key, "DUPLICATE_EVIDENCE_ID", f"Duplicate evidence_id: {record['evidence_id']}"))
                    evidence_ids.add(record["evidence_id"])
    claims = payload.get("claims_register", [])
    if isinstance(claims, list):
        for claim in claims:
            if isinstance(claim, Mapping) and claim.get("status") == "verified":
                refs = claim.get("evidence_ids", [])
                if not refs or any(ref not in evidence_ids for ref in refs):
                    issues.append(ResearchIssue(48, "claims_register", "UNSUPPORTED_VERIFIED_CLAIM",
                                                "A verified claim must reference existing evidence IDs"))
    for field in ("copyright_reviews", "license_reviews"):
        records = payload.get(field, [])
        if isinstance(records, list):
            for record in records:
                if isinstance(record, Mapping) and record.get("rights_status") not in {
                    "cleared", "permission_required", "restricted", "unknown", "public_domain", "original"
                }:
                    issues.append(ResearchIssue(45 if field == "copyright_reviews" else 46, field,
                                                "UNKNOWN_RIGHTS_STATUS", "Rights status must use a controlled value"))
    return issues


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def build_research_package(
    payload: Mapping[str, Any],
    *,
    charter_sha256: str,
    approvals: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Create a deterministic package candidate with an explicit handoff gate."""
    issues = validate_research_inputs(payload)
    if not _nonempty_text(charter_sha256) or len(charter_sha256) != 64:
        issues.append(ResearchIssue(50, "charter_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                    "A SHA-256 reference to the accepted Stage 01 charter is required"))
    approvals = approvals or {}
    pending_rights = []
    for field in ("copyright_reviews", "license_reviews"):
        for record in payload.get(field, []) if isinstance(payload.get(field, []), list) else []:
            if isinstance(record, Mapping) and record.get("rights_status") in {"unknown", "permission_required", "restricted"}:
                pending_rights.append(record.get("asset_id", "UNIDENTIFIED_ASSET"))
    handoff_decision = approvals.get("50", {})
    handoff_valid = (
        isinstance(handoff_decision, Mapping)
        and handoff_decision.get("approved") is True
        and _nonempty_text(handoff_decision.get("approver"))
        and _nonempty_text(handoff_decision.get("decision_id"))
    )
    status = "NEEDS_INPUT" if issues else (
        "RIGHTS_REVIEW_REQUIRED" if pending_rights else
        "HUMAN_HANDOFF_REQUIRED" if not handoff_valid else "READY_FOR_CREATIVE_DEVELOPMENT"
    )
    body = {
        "artifact_type": "GENESIS_RESEARCH_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [number for number, *_ in CONTRACTS],
        "upstream": {"stage": 1, "charter_sha256": charter_sha256},
        "payload": dict(payload),
        "handoff_approval": dict(handoff_decision) if isinstance(handoff_decision, Mapping) else {},
        "pending_rights_review": sorted(set(pending_rights)),
        "validation_issues": [issue.__dict__ for issue in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
"