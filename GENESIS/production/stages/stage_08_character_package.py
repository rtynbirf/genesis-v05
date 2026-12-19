"""Stage 08 — character development and identity package (171–212)."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping

CONTRACTS = [
    (171, "Определение списка главных персонажей.", "main_characters", "character_list"),
    (172, "Определение второстепенных персонажей.", "supporting_characters", "character_list"),
    (173, "Определение массовки и фоновых персонажей.", "background_characters", "character_list"),
    (174, "Разработка биографии каждого персонажа.", "biographies", "character_map"),
    (175, "Определение возраста и физических особенностей.", "age_physical_traits", "character_map"),
    (176, "Определение характера.", "personalities", "character_map"),
    (177, "Определение темперамента.", "temperaments", "character_map"),
    (178, "Определение привычек и манер.", "habits_mannerisms", "character_map"),
    (179, "Определение мотивации.", "motivations", "character_map"),
    (180, "Определение страхов и слабостей.", "fears_weaknesses", "character_map"),
    (181, "Определение сильных сторон.", "strengths", "character_map"),
    (182, "Определение индивидуальных особенностей поведения.", "behavior_signatures", "character_map"),
    (183, "Определение характера движения.", "movement_character", "character_map"),
    (184, "Определение пластики.", "body_language", "character_map"),
    (185, "Определение мимики.", "facial_expression_language", "character_map"),
    (186, "Определение эмоционального диапазона.", "emotional_range", "character_map"),
    (187, "Разработка силуэта.", "silhouettes", "character_map"),
    (188, "Разработка пропорций.", "proportions", "character_map"),
    (189, "Разработка анатомии и стилизации.", "anatomy_stylization", "character_map"),
    (190, "Разработка формы головы.", "head_shapes", "character_map"),
    (191, "Разработка глаз.", "eyes", "character_map"),
    (192, "Разработка носа, рта и других особенностей лица.", "facial_features", "character_map"),
    (193, "Разработка причёски.", "hairstyles", "character_map"),
    (194, "Разработка одежды.", "clothing", "character_map"),
    (195, "Разработка обуви.", "footwear", "character_map"),
    (196, "Разработка аксессуаров.", "accessories", "character_map"),
    (197, "Разработка цветовой палитры персонажа.", "character_palettes", "character_map"),
    (198, "Создание Character Concept Art.", "concept_art", "artifact_map"),
    (199, "Создание Character Turnaround.", "turnarounds", "artifact_map"),
    (200, "Создание Character Model Sheet.", "model_sheets", "artifact_map"),
    (201, "Создание Expression Sheet.", "expression_sheets", "artifact_map"),
    (202, "Создание Pose Sheet.", "pose_sheets", "artifact_map"),
    (203, "Создание Gesture Sheet.", "gesture_sheets", "artifact_map"),
    (204, "Создание Mouth Shape Sheet.", "mouth_shape_sheets", "artifact_map"),
    (205, "Создание Character Lineup.", "character_lineup", "artifact"),
    (206, "Создание Character Relationship Map.", "relationship_map", "relationship_map"),
    (207, "Создание Character Identity Package.", "character_identity_package", "identity_package"),
    (208, "Проверка узнаваемости персонажа с разных ракурсов.", "recognition_review", "review_map"),
    (209, "Проверка сохранения пропорций.", "proportion_review", "review_map"),
    (210, "Проверка эмоциональной выразительности.", "expression_review", "review_map"),
    (211, "Проверка возможности анимации.", "animation_feasibility_review", "review_map"),
    (212, "Утверждение дизайна персонажей.", "approval", "approval"),
]

@dataclass(frozen=True)
class CharacterIssue:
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
    if kind == "character_list":
        return isinstance(value, list) and all(isinstance(x, Mapping) and _text(x.get("character_id"))
            and _text(x.get("name")) and _text(x.get("role")) for x in value)
    if kind == "character_map":
        return isinstance(value, Mapping) and bool(value) and all(_text(k) and (
            _text(v) or isinstance(v, list) and bool(v) or isinstance(v, Mapping) and bool(v))
            for k, v in value.items())
    if kind == "artifact_map":
        return isinstance(value, Mapping) and bool(value) and all(_text(k) and _artifact(v) for k, v in value.items())
    if kind == "artifact":
        return _artifact(value)
    if kind == "relationship_map":
        return isinstance(value, list) and all(isinstance(x, Mapping) and _text(x.get("character_a"))
            and _text(x.get("character_b")) and _text(x.get("relationship")) for x in value)
    if kind == "identity_package":
        return isinstance(value, Mapping) and _text(value.get("package_id")) \
            and isinstance(value.get("characters"), Mapping) and bool(value["characters"]) \
            and all(_text(cid) and isinstance(spec, Mapping)
                    and isinstance(spec.get("immutable_features"), list) and bool(spec["immutable_features"])
                    and isinstance(spec.get("allowed_variations"), list)
                    for cid, spec in value["characters"].items())
    if kind == "review_map":
        return isinstance(value, Mapping) and bool(value) and all(_text(k) and isinstance(v, Mapping)
            and v.get("result") in {"pass", "revise", "fail"} and _text(v.get("reviewer"))
            and _text(v.get("notes")) for k, v in value.items())
    if kind == "approval":
        return isinstance(value, Mapping) and value.get("approved") in (True, False) \
            and _text(value.get("approver")) and _text(value.get("decision_id"))
    raise ValueError(f"unknown character contract kind: {kind}")

def validate_character_inputs(payload: Mapping[str, Any]) -> list[CharacterIssue]:
    issues: list[CharacterIssue] = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(CharacterIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(CharacterIssue(number, field, "INVALID", f"Invalid character input for source item {number}: {title}"))

    role_fields = ("main_characters", "supporting_characters", "background_characters")
    all_ids = []
    for field in role_fields:
        all_ids.extend(x.get("character_id") for x in payload.get(field, []) if isinstance(x, Mapping))
    if len(all_ids) != len(set(all_ids)):
        issues.append(CharacterIssue(171, "main_characters", "DUPLICATE_CHARACTER_ID", "Character IDs must be unique across all role groups"))
    known = set(all_ids)
    per_character = ("biographies", "age_physical_traits", "personalities", "temperaments", "habits_mannerisms",
                     "motivations", "fears_weaknesses", "strengths", "behavior_signatures", "movement_character",
                     "body_language", "facial_expression_language", "emotional_range", "silhouettes", "proportions",
                     "anatomy_stylization", "head_shapes", "eyes", "facial_features", "hairstyles", "clothing",
                     "footwear", "accessories", "character_palettes", "concept_art", "turnarounds", "model_sheets",
                     "expression_sheets", "pose_sheets", "gesture_sheets", "mouth_shape_sheets")
    for field in per_character:
        value = payload.get(field)
        if isinstance(value, Mapping) and any(k not in known for k in value):
            number = next(n for n, _, f, _ in CONTRACTS if f == field)
            issues.append(CharacterIssue(number, field, "UNKNOWN_CHARACTER_REFERENCE", "Every character map key must reference a declared character"))
    for field in ("recognition_review", "proportion_review", "expression_review", "animation_feasibility_review"):
        value = payload.get(field)
        if isinstance(value, Mapping) and set(value) != known:
            number = next(n for n, _, f, _ in CONTRACTS if f == field)
            issues.append(CharacterIssue(number, field, "REVIEW_COVERAGE_MISMATCH", "Every declared character must have a review result"))
        if isinstance(value, Mapping) and any(x.get("result") != "pass" for x in value.values() if isinstance(x, Mapping)):
            number = next(n for n, _, f, _ in CONTRACTS if f == field)
            issues.append(CharacterIssue(number, field, "REVIEW_NOT_PASSED", "All character design reviews must pass"))
    for relationship in payload.get("relationship_map", []) if isinstance(payload.get("relationship_map", []), list) else []:
        if isinstance(relationship, Mapping) and (relationship.get("character_a") not in known or relationship.get("character_b") not in known):
            issues.append(CharacterIssue(206, "relationship_map", "UNKNOWN_CHARACTER_REFERENCE", "Relationships must reference declared characters"))
    identity = payload.get("character_identity_package")
    if isinstance(identity, Mapping) and set(identity.get("characters", {})) != known:
        issues.append(CharacterIssue(207, "character_identity_package", "IDENTITY_COVERAGE_MISMATCH", "Identity package must cover every declared character exactly"))
    approval = payload.get("approval")
    if isinstance(approval, Mapping) and approval.get("approved") is True:
        failed = [f for f in ("recognition_review", "proportion_review", "expression_review", "animation_feasibility_review")
                  if not isinstance(payload.get(f), Mapping) or any(x.get("result") != "pass" for x in payload[f].values() if isinstance(x, Mapping))]
        if failed:
            issues.append(CharacterIssue(212, "approval", "APPROVAL_WITH_FAILED_REVIEWS", f"Cannot approve character designs with failed reviews: {', '.join(failed)}"))
    return issues

def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)

def build_character_package(payload: Mapping[str, Any], *, visual_direction_sha256: str) -> dict[str, Any]:
    issues = validate_character_inputs(payload)
    if not _text(visual_direction_sha256) or len(visual_direction_sha256) != 64 or any(
            c not in "0123456789abcdef" for c in visual_direction_sha256.lower()):
        issues.append(CharacterIssue(212, "visual_direction_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                     "A valid SHA-256 reference to the Stage 07 Visual Direction Package is required"))
    approval = payload.get("approval", {})
    approved = isinstance(approval, Mapping) and approval.get("approved") is True
    status = "NEEDS_INPUT" if issues else ("APPROVED_CHARACTER_DESIGNS" if approved else "HUMAN_APPROVAL_REQUIRED")
    body = {
        "artifact_type": "GENESIS_CHARACTER_DEVELOPMENT_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [n for n, *_ in CONTRACTS],
        "upstream": {"stage": 7, "visual_direction_sha256": visual_direction_sha256},
        "payload": dict(payload),
        "validation_issues": [i.__dict__ for i in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
