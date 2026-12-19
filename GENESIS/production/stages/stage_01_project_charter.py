"""Stage 01 — project charter and production strategy (source items 001–030).

Deterministic intake and validation only. It never invents project decisions:
missing data is reported, and designated human decisions remain approval gates.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping


# (source number, exact source title, payload field, value kind, human gate)
CONTRACTS = [
    (1, "Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат.", "product_type", "text", False),
    (2, "Определение основной цели произведения.", "primary_goal", "text", False),
    (3, "Определение целевой аудитории.", "target_audience", "text", False),
    (4, "Определение возрастной группы зрителей.", "age_group", "text", False),
    (5, "Определение предполагаемой платформы просмотра.", "viewing_platform", "text", False),
    (6, "Определение формата распространения: кинотеатр, телевидение, YouTube, стриминговая платформа, социальные сети.", "distribution_formats", "list", False),
    (7, "Определение жанра.", "genre", "text", False),
    (8, "Определение поджанра и сочетания жанров.", "subgenres", "text_or_list", False),
    (9, "Определение художественной концепции.", "artistic_concept", "text", True),
    (10, "Определение эмоционального воздействия на зрителя.", "emotional_intent", "text", True),
    (11, "Определение образовательной, развлекательной или информационной составляющей.", "content_purpose", "text", False),
    (12, "Определение продолжительности произведения.", "duration_seconds", "positive_number", True),
    (13, "Определение количества эпизодов и сезонов, если это сериал.", "series_structure", "series_structure", False),
    (14, "Определение технических характеристик будущего продукта.", "technical_specs", "mapping", False),
    (15, "Определение производственного метода: 2D, 3D, stop-motion, hybrid, motion graphics или смешанная технология.", "production_methods", "list", False),
    (16, "Определение визуального и повествовательного масштаба.", "scope", "mapping", False),
    (17, "Определение производственных ограничений.", "constraints", "list_allow_empty", False),
    (18, "Определение бюджета или доступных ресурсов.", "budget_resources", "mapping", True),
    (19, "Определение календарного плана.", "schedule", "mapping", True),
    (20, "Определение состава производственной команды или автоматизированных производственных агентов.", "team", "list", False),
    (21, "Определение ответственных за творческие и технические решения.", "decision_owners", "mapping", True),
    (22, "Создание производственного регламента.", "production_regulation", "mapping", True),
    (23, "Создание структуры проекта и системы идентификаторов.", "project_structure", "mapping", False),
    (24, "Создание системы управления задачами.", "task_management", "mapping", False),
    (25, "Создание системы версионирования.", "version_control", "mapping", False),
    (26, "Создание системы хранения исходников и производственных материалов.", "storage_policy", "mapping", False),
    (27, "Создание правил утверждения материалов.", "approval_rules", "mapping", True),
    (28, "Создание системы контроля качества.", "quality_control", "mapping", False),
    (29, "Создание системы регистрации изменений и производственных решений.", "change_log_policy", "mapping", False),
    (30, "Формирование критериев завершения проекта и приёмки результата.", "acceptance_criteria", "mapping_or_list", True),
]

HUMAN_GATE_IDS = {number for number, _, _, _, gate in CONTRACTS if gate}


@dataclass(frozen=True)
class ValidationIssue:
    source_number: int
    field: str
    code: str
    message: str


def _valid_value(kind: str, value: Any) -> bool:
    if kind == "text":
        return isinstance(value, str) and bool(value.strip())
    if kind == "list":
        return isinstance(value, list) and bool(value) and all(isinstance(x, str) and x.strip() for x in value)
    if kind == "text_or_list":
        return (
            (isinstance(value, str) and bool(value.strip()))
            or (isinstance(value, list) and all(isinstance(x, str) and x.strip() for x in value))
        )
    if kind == "list_allow_empty":
        return isinstance(value, list) and all(isinstance(x, str) and x.strip() for x in value)
    if kind == "positive_number":
        return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0
    if kind == "mapping":
        return isinstance(value, Mapping) and bool(value)
    if kind == "mapping_or_list":
        return (
            (isinstance(value, Mapping) and bool(value))
            or (isinstance(value, list) and bool(value) and all(isinstance(x, str) and x.strip() for x in value))
        )
    if kind == "series_structure":
        if not isinstance(value, Mapping):
            return False
        if value.get("applicability") == "not_applicable":
            return isinstance(value.get("reason"), str) and bool(value["reason"].strip())
        return (
            isinstance(value.get("episode_count"), int) and value["episode_count"] > 0
            and isinstance(value.get("season_count"), int) and value["season_count"] > 0
        )
    raise ValueError(f"unknown contract value kind: {kind}")


def validate_project_charter(payload: Mapping[str, Any]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for number, title, field, kind, _gate in CONTRACTS:
        if field not in payload:
            issues.append(ValidationIssue(number, field, "MISSING", f"Required input for source item {number} is missing"))
        elif not _valid_value(kind, payload[field]):
            issues.append(ValidationIssue(number, field, "INVALID_TYPE_OR_VALUE", f"Invalid value for source item {number}: {title}"))
    product_type = payload.get("product_type")
    if isinstance(product_type, str) and product_type.casefold() in {"сериал", "series", "tv series"}:
        structure = payload.get("series_structure")
        if isinstance(structure, Mapping) and structure.get("applicability") == "not_applicable":
            issues.append(ValidationIssue(13, "series_structure", "CONTRADICTION", "Series requires episode_count and season_count"))
    return issues


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def build_project_charter(
    payload: Mapping[str, Any],
    approvals: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a reproducible charter candidate; never impersonate a human approver."""
    issues = validate_project_charter(payload)
    approval_map = approvals or {}
    pending = []
    for number in sorted(HUMAN_GATE_IDS):
        decision = approval_map.get(str(number))
        if not isinstance(decision, Mapping) or decision.get("approved") is not True:
            pending.append(number)
            continue
        if not all(isinstance(decision.get(key), str) and decision[key].strip()
                   for key in ("approver", "decision_id")):
            issues.append(ValidationIssue(number, "approval", "INVALID_APPROVAL_EVIDENCE",
                                          "Approval requires approver and decision_id"))
    status = "NEEDS_INPUT" if issues else ("HUMAN_APPROVAL_REQUIRED" if pending else "READY_FOR_INTEGRATION")
    body = {
        "artifact_type": "GENESIS_PROJECT_CHARTER",
        "schema_version": "1.0.0",
        "source_items": [number for number, *_ in CONTRACTS],
        "payload": dict(payload),
        "human_gates": {
            str(number): dict(approval_map[str(number)])
            for number in sorted(HUMAN_GATE_IDS) if str(number) in approval_map
        },
        "pending_human_approvals": pending,
        "validation_issues": [issue.__dict__ for issue in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
