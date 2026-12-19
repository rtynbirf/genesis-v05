"""Stage 07 — directing concept and visual language (source items 150–170)."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping

CONTRACTS = [
    (150, "Определение режиссёрского видения.", "directorial_vision", "text"),
    (151, "Определение характера повествования.", "narrative_character", "text"),
    (152, "Определение визуальной драматургии.", "visual_dramaturgy", "text"),
    (153, "Определение визуальной метафоры произведения.", "visual_metaphor", "text"),
    (154, "Определение художественного направления.", "art_direction", "text"),
    (155, "Определение принципов композиции.", "composition_principles", "list"),
    (156, "Определение принципов визуальной иерархии.", "visual_hierarchy", "list"),
    (157, "Определение принципов работы с цветом.", "color_principles", "mapping"),
    (158, "Определение световой концепции.", "lighting_concept", "mapping"),
    (159, "Определение визуального ритма.", "visual_rhythm", "mapping"),
    (160, "Определение принципов движения камеры.", "camera_language", "mapping"),
    (161, "Определение принципов движения персонажей.", "character_motion_language", "mapping"),
    (162, "Определение принципов работы с пространством.", "spatial_language", "mapping"),
    (163, "Определение степени реализма или стилизации.", "realism_stylization", "mapping"),
    (164, "Определение принципов визуальной выразительности.", "visual_expression_principles", "list"),
    (165, "Разработка визуальных референсных подборок.", "visual_reference_sets", "reference_sets"),
    (166, "Создание Style Frames.", "style_frames", "artifact_list"),
    (167, "Создание Moodboard.", "moodboard", "artifact"),
    (168, "Создание Look Development Guide.", "look_development_guide", "artifact"),
    (169, "Создание Visual Direction Bible.", "visual_direction_bible", "artifact"),
    (170, "Утверждение режиссёрско-художественного направления.", "approval", "approval"),
]

@dataclass(frozen=True)
class VisualDirectionIssue:
    source_number: int
    field: str
    code: str
    message: str

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def _artifact(v: Any) -> bool:
    return isinstance(v, Mapping) and _text(v.get("artifact_id")) and _text(v.get("uri")) \
        and _text(v.get("description")) and _text(v.get("version"))

def _valid(kind: str, value: Any) -> bool:
    if kind == "text":
        return _text(value)
    if kind == "list":
        return isinstance(value, list) and bool(value) and all(_text(x) for x in value)
    if kind == "mapping":
        return isinstance(value, Mapping) and bool(value) and all(_text(k) and (_text(v) or isinstance(v, list) or isinstance(v, Mapping)) for k, v in value.items())
    if kind == "reference_sets":
        return isinstance(value, list) and bool(value) and all(
            isinstance(x, Mapping) and _text(x.get("set_id")) and _text(x.get("purpose"))
            and isinstance(x.get("references"), list) and bool(x["references"])
            and all(isinstance(ref, Mapping) and _text(ref.get("source_uri"))
                    and _text(ref.get("creator")) and _text(ref.get("license_status"))
                    for ref in x["references"]) for x in value)
    if kind == "artifact_list":
        return isinstance(value, list) and bool(value) and all(_artifact(x) for x in value)
    if kind == "artifact":
        return _artifact(value)
    if kind == "approval":
        return isinstance(value, Mapping) and value.get("approved") in (True, False) \
            and _text(value.get("approver")) and _text(value.get("decision_id"))
    raise ValueError(f"unknown visual direction contract kind: {kind}")

def validate_visual_direction_inputs(payload: Mapping[str, Any]) -> list[VisualDirectionIssue]:
    issues: list[VisualDirectionIssue] = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(VisualDirectionIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(VisualDirectionIssue(number, field, "INVALID", f"Invalid visual direction input for source item {number}: {title}"))

    approval = payload.get("approval")
    if isinstance(approval, Mapping) and approval.get("approved") is True:
        required_artifacts = ("style_frames", "moodboard", "look_development_guide", "visual_direction_bible")
        missing = [field for field in required_artifacts if field not in payload or not _valid(
            "artifact_list" if field == "style_frames" else "artifact", payload[field])]
        if missing:
            issues.append(VisualDirectionIssue(170, "approval", "APPROVAL_WITHOUT_ARTIFACTS",
                                               f"Cannot approve direction without complete visual artifacts: {', '.join(missing)}"))
    return issues

def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)

def build_visual_direction_package(payload: Mapping[str, Any], *, breakdown_package_sha256: str) -> dict[str, Any]:
    issues = validate_visual_direction_inputs(payload)
    if not _text(breakdown_package_sha256) or len(breakdown_package_sha256) != 64 or any(
            c not in "0123456789abcdef" for c in breakdown_package_sha256.lower()):
        issues.append(VisualDirectionIssue(170, "breakdown_package_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                           "A valid SHA-256 reference to the Stage 06 Production Breakdown Package is required"))
    approval = payload.get("approval", {})
    approved = isinstance(approval, Mapping) and approval.get("approved") is True
    status = "NEEDS_INPUT" if issues else ("APPROVED_FOR_CHARACTER_DESIGN" if approved else "HUMAN_APPROVAL_REQUIRED")
    body = {
        "artifact_type": "GENESIS_VISUAL_DIRECTION_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [n for n, *_ in CONTRACTS],
        "upstream": {"stage": 6, "production_breakdown_sha256": breakdown_package_sha256},
        "payload": dict(payload),
        "validation_issues": [i.__dict__ for i in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
