"""Stage 03 — concept development (source items 051–069).

Generates structured concept candidates from supplied ideas, evaluates them against
explicit criteria, and keeps selection/approval under human authority.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping

CONTRACTS = [
    (51, "Генерация первоначальных идей.", "initial_ideas", "nonempty_list"),
    (52, "Поиск центральной идеи произведения.", "central_idea", "text"),
    (53, "Формирование уникального творческого замысла.", "creative_premise", "text"),
    (54, "Определение главной темы.", "main_theme", "text"),
    (55, "Определение основной мысли.", "core_message", "text"),
    (56, "Определение проблемы или конфликта.", "central_conflict", "text"),
    (57, "Определение уникального отличия произведения.", "differentiator", "text"),
    (58, "Формирование логлайна.", "logline", "text"),
    (59, "Создание краткого синопсиса.", "synopsis", "text"),
    (60, "Разработка нескольких вариантов концепции.", "concept_variants", "concept_list"),
    (61, "Сравнение концепций по оригинальности, выразительности, реализуемости и потенциалу.", "evaluations", "evaluation_list"),
    (62, "Проверка соответствия аудитории.", "audience_fit", "mapping"),
    (63, "Проверка драматургического потенциала.", "dramatic_potential", "mapping"),
    (64, "Проверка визуального потенциала.", "visual_potential", "mapping"),
    (65, "Проверка возможности создания выразительных анимационных сцен.", "animation_scene_potential", "mapping"),
    (66, "Проверка возможности развития идеи в серию или франшизу, если это предусмотрено.", "franchise_potential", "applicable_mapping"),
    (67, "Выбор основной концепции.", "selected_concept_id", "text"),
    (68, "Формирование Concept Package.", "package_metadata", "mapping"),
    (69, "Утверждение концепции.", "approval", "approval"),
]

@dataclass(frozen=True)
class ConceptIssue:
    source_number: int
    field: str
    code: str
    message: str

def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def _valid(kind: str, value: Any) -> bool:
    if kind == "text":
        return _text(value)
    if kind == "nonempty_list":
        return isinstance(value, list) and bool(value) and all(_text(x) for x in value)
    if kind == "mapping":
        return isinstance(value, Mapping) and bool(value)
    if kind == "concept_list":
        return isinstance(value, list) and len(value) >= 2 and all(
            isinstance(x, Mapping) and _text(x.get("concept_id")) and _text(x.get("title"))
            and _text(x.get("premise")) for x in value)
    if kind == "evaluation_list":
        return isinstance(value, list) and len(value) >= 2 and all(
            isinstance(x, Mapping) and _text(x.get("concept_id"))
            and all(isinstance(x.get(k), (int, float)) and not isinstance(x.get(k), bool)
                    and 0 <= x[k] <= 5 for k in ("originality", "expressiveness", "feasibility", "potential"))
            and _text(x.get("rationale")) for x in value)
    if kind == "applicable_mapping":
        return isinstance(value, Mapping) and (
            (value.get("applicability") == "not_applicable" and _text(value.get("reason")))
            or (value.get("applicability") == "applicable" and len(value) > 1))
    if kind == "approval":
        return isinstance(value, Mapping) and value.get("approved") in (True, False) and (
            _text(value.get("approver")) and _text(value.get("decision_id")))
    raise ValueError(f"unknown concept contract kind: {kind}")

def validate_concept_inputs(payload: Mapping[str, Any]) -> list[ConceptIssue]:
    issues = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(ConceptIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(ConceptIssue(number, field, "INVALID", f"Invalid input for source item {number}: {title}"))
    variants = payload.get("concept_variants", [])
    evaluations = payload.get("evaluations", [])
    if isinstance(variants, list) and isinstance(evaluations, list):
        variant_ids = [x.get("concept_id") for x in variants if isinstance(x, Mapping)]
        evaluation_ids = [x.get("concept_id") for x in evaluations if isinstance(x, Mapping)]
        if len(variant_ids) != len(set(variant_ids)):
            issues.append(ConceptIssue(60, "concept_variants", "DUPLICATE_CONCEPT_ID", "Concept IDs must be unique"))
        if set(variant_ids) != set(evaluation_ids):
            issues.append(ConceptIssue(61, "evaluations", "EVALUATION_COVERAGE", "Every concept variant must have exactly one evaluation"))
    selected = payload.get("selected_concept_id")
    if _text(selected) and isinstance(variants, list):
        if selected not in [x.get("concept_id") for x in variants if isinstance(x, Mapping)]:
            issues.append(ConceptIssue(67, "selected_concept_id", "UNKNOWN_CONCEPT", "Selected concept must reference a submitted variant"))
    approval = payload.get("approval")
    if isinstance(approval, Mapping) and approval.get("approved") is True and not _text(selected):
        issues.append(ConceptIssue(69, "approval", "APPROVAL_WITHOUT_SELECTION", "A concept cannot be approved before selection"))
    return issues

def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)

def build_concept_package(payload: Mapping[str, Any], *, research_package_sha256: str) -> dict[str, Any]:
    issues = validate_concept_inputs(payload)
    if not _text(research_package_sha256) or len(research_package_sha256) != 64:
        issues.append(ConceptIssue(68, "research_package_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                   "A SHA-256 reference to the Stage 02 Research Package is required"))
    approval = payload.get("approval", {})
    approved = isinstance(approval, Mapping) and approval.get("approved") is True
    status = "NEEDS_INPUT" if issues else ("APPROVED_FOR_STORY_DEVELOPMENT" if approved else "HUMAN_APPROVAL_REQUIRED")
    body = {
        "artifact_type": "GENESIS_CONCEPT_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [n for n, *_ in CONTRACTS],
        "upstream": {"stage": 2, "research_package_sha256": research_package_sha256},
        "payload": dict(payload),
        "validation_issues": [i.__dict__ for i in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
