"""Stage 06 — screenplay breakdown and production analytics (126–149)."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping

CONTRACTS = [
    (126, "Разбор сценария по сценам.", "scene_breakdown", "mapping_list"),
    (127, "Разбор сцен по шотам.", "shot_breakdown", "shot_list"),
    (128, "Определение количества шотов.", "shot_count", "positive_int"),
    (129, "Определение персонажей в каждом шоте.", "shot_characters", "list_map"),
    (130, "Определение реквизита.", "shot_props", "list_map"),
    (131, "Определение локаций.", "shot_locations", "text_map"),
    (132, "Определение окружения.", "shot_environment", "list_map"),
    (133, "Определение сложных анимационных действий.", "complex_animation_actions", "list_map"),
    (134, "Определение взаимодействий персонажей.", "character_interactions", "list_map"),
    (135, "Определение взаимодействий с предметами.", "prop_interactions", "list_map"),
    (136, "Определение физических эффектов.", "physical_effects", "list_map"),
    (137, "Определение визуальных эффектов.", "visual_effects", "list_map"),
    (138, "Определение специальных технических требований.", "technical_requirements", "list_map"),
    (139, "Определение необходимых ассетов.", "required_assets", "asset_list"),
    (140, "Определение повторно используемых ассетов.", "reusable_assets", "asset_list"),
    (141, "Определение новых ассетов.", "new_assets", "asset_list"),
    (142, "Определение зависимостей между сценами и ассетами.", "dependencies", "dependency_list"),
    (143, "Оценка сложности каждого шота.", "shot_complexity", "score_map"),
    (144, "Оценка производственных затрат.", "production_costs", "cost_map"),
    (145, "Оценка рисков.", "production_risks", "risk_list"),
    (146, "Формирование Shot List.", "shot_list_artifact", "text"),
    (147, "Формирование Asset Breakdown.", "asset_breakdown_artifact", "text"),
    (148, "Формирование Production Breakdown.", "production_breakdown_artifact", "text"),
    (149, "Формирование первоначальной очереди производства.", "initial_production_queue", "queue_list"),
]

@dataclass(frozen=True)
class BreakdownIssue:
    source_number: int
    field: str
    code: str
    message: str

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def _valid(kind: str, value: Any) -> bool:
    if kind == "text":
        return _text(value)
    if kind == "positive_int":
        return isinstance(value, int) and not isinstance(value, bool) and value > 0
    if kind == "mapping_list":
        return isinstance(value, list) and bool(value) and all(isinstance(x, Mapping) and _text(x.get("scene_id")) for x in value)
    if kind == "shot_list":
        return isinstance(value, list) and bool(value) and all(
            isinstance(x, Mapping) and _text(x.get("shot_id")) and _text(x.get("scene_id"))
            and _text(x.get("description")) and _text(x.get("shot_type")) for x in value)
    if kind in {"list_map", "text_map"}:
        return isinstance(value, Mapping) and all(_text(k) and (
            isinstance(v, list) and all(_text(x) or isinstance(x, Mapping) for x in v)
            if kind == "list_map" else _text(v)) for k, v in value.items())
    if kind == "asset_list":
        return isinstance(value, list) and all(isinstance(x, Mapping) and _text(x.get("asset_id"))
            and _text(x.get("asset_type")) and _text(x.get("description")) for x in value)
    if kind == "dependency_list":
        return isinstance(value, list) and all(isinstance(x, Mapping) and _text(x.get("source_id"))
            and _text(x.get("depends_on")) and _text(x.get("dependency_type")) for x in value)
    if kind == "score_map":
        return isinstance(value, Mapping) and bool(value) and all(_text(k) and isinstance(v, (int, float))
            and not isinstance(v, bool) and 1 <= v <= 5 for k, v in value.items())
    if kind == "cost_map":
        return isinstance(value, Mapping) and bool(value) and all(_text(k) and isinstance(v, Mapping)
            and isinstance(v.get("estimate"), (int, float)) and v["estimate"] >= 0
            and _text(v.get("unit")) for k, v in value.items())
    if kind == "risk_list":
        return isinstance(value, list) and all(isinstance(x, Mapping) and _text(x.get("risk_id"))
            and _text(x.get("description")) and x.get("severity") in {"low", "medium", "high", "critical"}
            and _text(x.get("mitigation")) for x in value)
    if kind == "queue_list":
        return isinstance(value, list) and bool(value) and all(isinstance(x, Mapping)
            and _text(x.get("task_id")) and _text(x.get("shot_id"))
            and _text(x.get("owner")) and isinstance(x.get("dependencies"), list) for x in value)
    raise ValueError(f"unknown breakdown contract kind: {kind}")

def validate_breakdown_inputs(payload: Mapping[str, Any]) -> list[BreakdownIssue]:
    issues: list[BreakdownIssue] = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(BreakdownIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(BreakdownIssue(number, field, "INVALID", f"Invalid breakdown input for source item {number}: {title}"))

    shots = payload.get("shot_breakdown", [])
    shot_ids = [x.get("shot_id") for x in shots if isinstance(x, Mapping)]
    if len(shot_ids) != len(set(shot_ids)):
        issues.append(BreakdownIssue(127, "shot_breakdown", "DUPLICATE_SHOT_ID", "Shot IDs must be unique"))
    known_shots = set(shot_ids)
    if isinstance(payload.get("shot_count"), int) and payload["shot_count"] != len(shot_ids):
        issues.append(BreakdownIssue(128, "shot_count", "SHOT_COUNT_MISMATCH", "Declared shot count must equal the shot breakdown"))
    scene_ids = {x.get("scene_id") for x in payload.get("scene_breakdown", []) if isinstance(x, Mapping)}
    if isinstance(shots, list) and any(isinstance(x, Mapping) and x.get("scene_id") not in scene_ids for x in shots):
        issues.append(BreakdownIssue(127, "shot_breakdown", "UNKNOWN_SCENE_REFERENCE", "Every shot must reference a scene from the screenplay breakdown"))
    shot_maps = ("shot_characters", "shot_props", "shot_locations", "shot_environment",
                 "complex_animation_actions", "character_interactions", "prop_interactions",
                 "physical_effects", "visual_effects", "technical_requirements", "shot_complexity")
    for field in shot_maps:
        value = payload.get(field)
        if isinstance(value, Mapping) and any(k not in known_shots for k in value):
            number = next(n for n, _, f, _ in CONTRACTS if f == field)
            issues.append(BreakdownIssue(number, field, "UNKNOWN_SHOT_REFERENCE", "Map keys must reference declared shot IDs"))
    for field in ("required_assets", "reusable_assets", "new_assets"):
        value = payload.get(field, [])
        ids = [x.get("asset_id") for x in value if isinstance(x, Mapping)]
        if len(ids) != len(set(ids)):
            number = next(n for n, _, f, _ in CONTRACTS if f == field)
            issues.append(BreakdownIssue(number, field, "DUPLICATE_ASSET_ID", "Asset IDs must be unique within each asset collection"))
    known_assets = {x.get("asset_id") for field in ("required_assets", "reusable_assets", "new_assets")
                    for x in payload.get(field, []) if isinstance(x, Mapping)}
    for dep in payload.get("dependencies", []) if isinstance(payload.get("dependencies", []), list) else []:
        if isinstance(dep, Mapping) and (dep.get("source_id") not in known_shots | known_assets
                                         or dep.get("depends_on") not in known_shots | known_assets):
            issues.append(BreakdownIssue(142, "dependencies", "UNKNOWN_DEPENDENCY_REFERENCE", "Dependencies must reference declared shots or assets"))
    for task in payload.get("initial_production_queue", []) if isinstance(payload.get("initial_production_queue", []), list) else []:
        if isinstance(task, Mapping) and task.get("shot_id") not in known_shots:
            issues.append(BreakdownIssue(149, "initial_production_queue", "UNKNOWN_SHOT_REFERENCE", "Queue tasks must reference declared shots"))
    return issues

def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)

def build_breakdown_package(payload: Mapping[str, Any], *, script_package_sha256: str) -> dict[str, Any]:
    issues = validate_breakdown_inputs(payload)
    if not _text(script_package_sha256) or len(script_package_sha256) != 64 or any(
            c not in "0123456789abcdef" for c in script_package_sha256.lower()):
        issues.append(BreakdownIssue(149, "script_package_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                     "A valid SHA-256 reference to the Stage 05 Script Package is required"))
    status = "NEEDS_INPUT" if issues else "READY_FOR_PRODUCTION_PLANNING"
    body = {
        "artifact_type": "GENESIS_PRODUCTION_BREAKDOWN_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [n for n, *_ in CONTRACTS],
        "upstream": {"stage": 5, "script_package_sha256": script_package_sha256},
        "payload": dict(payload),
        "validation_issues": [i.__dict__ for i in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
