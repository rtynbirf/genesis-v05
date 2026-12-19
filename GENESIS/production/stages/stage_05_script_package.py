"""Stage 05 — screenplay development (source items 099–125).

Builds a versioned Script Package from an approved Story Package. Every source
item has an explicit input contract; scene timing, references, reviews and human
approval are validated before the package can advance.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping

CONTRACTS = [
    (99, "Создание сценарного плана.", "screenplay_outline", "text"),
    (100, "Разделение истории на акты.", "acts", "nonempty_list"),
    (101, "Разделение актов на последовательности.", "sequences", "nonempty_list"),
    (102, "Разделение последовательностей на сцены.", "scenes", "scene_list"),
    (103, "Разработка каждой сцены.", "scene_drafts", "scene_drafts"),
    (104, "Определение места и времени действия.", "scene_settings", "setting_map"),
    (105, "Определение участников сцены.", "scene_participants", "participant_map"),
    (106, "Определение цели сцены.", "scene_goals", "text_map"),
    (107, "Определение конфликта сцены.", "scene_conflicts", "text_map"),
    (108, "Определение действия и реакции персонажей.", "action_reaction_beats", "beat_map"),
    (109, "Разработка диалогов.", "dialogue", "dialogue_list"),
    (110, "Разработка закадрового текста, если необходим.", "voiceover", "optional_text"),
    (111, "Разработка ремарок.", "stage_directions", "text_map"),
    (112, "Разработка комедийных реплик и визуальных шуток.", "comedy_and_visual_gags", "list"),
    (113, "Разработка переходов между сценами.", "transitions", "transition_list"),
    (114, "Определение звуковых событий.", "sound_events", "event_list"),
    (115, "Определение музыкальных событий.", "music_events", "event_list"),
    (116, "Проверка продолжительности сцен.", "scene_timing_review", "timing_review"),
    (117, "Проверка диалоговой естественности.", "dialogue_naturalness_review", "review"),
    (118, "Проверка произносимости реплик.", "pronunciation_review", "review"),
    (119, "Проверка логики действий.", "action_logic_review", "review"),
    (120, "Проверка драматургической эффективности.", "dramatic_effectiveness_review", "review"),
    (121, "Проверка соответствия персонажам.", "character_voice_review", "review"),
    (122, "Проверка соответствия возрастной аудитории.", "age_suitability_review", "review"),
    (123, "Редактирование сценария.", "editorial_changes", "list"),
    (124, "Создание сценарных версий.", "versions", "version_list"),
    (125, "Утверждение сценария.", "approval", "approval"),
]

@dataclass(frozen=True)
class ScriptIssue:
    source_number: int
    field: str
    code: str
    message: str

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def _mapping(v: Any) -> bool:
    return isinstance(v, Mapping) and bool(v)

def _valid(kind: str, value: Any) -> bool:
    if kind == "text":
        return _text(value)
    if kind == "optional_text":
        return value is None or _text(value)
    if kind == "nonempty_list":
        return isinstance(value, list) and bool(value) and all(isinstance(x, Mapping) and bool(x) for x in value)
    if kind == "list":
        return isinstance(value, list) and all(_text(x) or _mapping(x) for x in value)
    if kind == "scene_list":
        return isinstance(value, list) and bool(value) and all(
            isinstance(x, Mapping) and _text(x.get("scene_id"))
            and _text(x.get("sequence_id")) and _text(x.get("slugline"))
            and _text(x.get("description")) for x in value)
    if kind == "scene_drafts":
        return isinstance(value, list) and bool(value) and all(
            isinstance(x, Mapping) and _text(x.get("scene_id"))
            and _text(x.get("action")) and isinstance(x.get("dialogue_lines"), list) for x in value)
    if kind == "setting_map":
        return _mapping(value) and all(_text(k) and isinstance(v, Mapping)
            and _text(v.get("location")) and _text(v.get("time")) for k, v in value.items())
    if kind in {"participant_map", "text_map"}:
        if not _mapping(value):
            return False
        return all(_text(k) and (isinstance(v, list) and all(_text(x) for x in v)
            if kind == "participant_map" else _text(v)) for k, v in value.items())
    if kind == "beat_map":
        return _mapping(value) and all(_text(k) and isinstance(v, list) and bool(v)
            and all(isinstance(x, Mapping) and _text(x.get("character"))
            and _text(x.get("action")) and _text(x.get("reaction")) for x in v)
            for k, v in value.items())
    if kind == "dialogue_list":
        return isinstance(value, list) and all(isinstance(x, Mapping)
            and _text(x.get("scene_id")) and _text(x.get("character"))
            and _text(x.get("line")) for x in value)
    if kind == "transition_list":
        return isinstance(value, list) and all(isinstance(x, Mapping)
            and _text(x.get("from_scene")) and _text(x.get("to_scene"))
            and _text(x.get("transition")) for x in value)
    if kind == "event_list":
        return isinstance(value, list) and all(isinstance(x, Mapping)
            and _text(x.get("scene_id")) and _text(x.get("event"))
            and (value is not None) for x in value)
    if kind == "timing_review":
        return isinstance(value, Mapping) and isinstance(value.get("scene_durations_seconds"), Mapping) \
            and all(_text(k) and isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
                    for k, v in value["scene_durations_seconds"].items()) \
            and isinstance(value.get("total_duration_seconds"), (int, float)) \
            and value["total_duration_seconds"] > 0 and _text(value.get("reviewer")) \
            and _text(value.get("notes"))
    if kind == "review":
        return isinstance(value, Mapping) and value.get("result") in {"pass", "revise", "fail"} \
            and _text(value.get("reviewer")) and _text(value.get("notes"))
    if kind == "version_list":
        return isinstance(value, list) and bool(value) and all(isinstance(x, Mapping)
            and _text(x.get("version_id")) and _text(x.get("revision"))
            and _text(x.get("change_summary")) for x in value)
    if kind == "approval":
        return isinstance(value, Mapping) and value.get("approved") in (True, False) \
            and _text(value.get("approver")) and _text(value.get("decision_id"))
    raise ValueError(f"unknown screenplay contract kind: {kind}")

def validate_script_inputs(payload: Mapping[str, Any]) -> list[ScriptIssue]:
    issues: list[ScriptIssue] = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(ScriptIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(ScriptIssue(number, field, "INVALID", f"Invalid screenplay input for source item {number}: {title}"))

    scenes = payload.get("scenes", [])
    scene_ids = [s.get("scene_id") for s in scenes if isinstance(s, Mapping)]
    if len(scene_ids) != len(set(scene_ids)):
        issues.append(ScriptIssue(102, "scenes", "DUPLICATE_SCENE_ID", "Scene IDs must be unique"))
    known = set(scene_ids)
    acts = payload.get("acts", [])
    act_ids = [x.get("act_id") for x in acts if isinstance(x, Mapping)]
    if isinstance(acts, list) and (len(act_ids) != len(set(act_ids)) or any(not _text(x) for x in act_ids)):
        issues.append(ScriptIssue(100, "acts", "DUPLICATE_OR_MISSING_ACT_ID", "Act IDs must be present and unique"))
    sequences = payload.get("sequences", [])
    sequence_ids = [x.get("sequence_id") for x in sequences if isinstance(x, Mapping)]
    if isinstance(sequences, list) and (len(sequence_ids) != len(set(sequence_ids)) or any(not _text(x) for x in sequence_ids)):
        issues.append(ScriptIssue(101, "sequences", "DUPLICATE_OR_MISSING_SEQUENCE_ID", "Sequence IDs must be present and unique"))
    for sequence in sequences if isinstance(sequences, list) else []:
        if isinstance(sequence, Mapping) and sequence.get("act_id") not in set(act_ids):
            issues.append(ScriptIssue(101, "sequences", "UNKNOWN_ACT_REFERENCE", "Every sequence must reference a declared act"))
    for scene in scenes if isinstance(scenes, list) else []:
        if isinstance(scene, Mapping) and scene.get("sequence_id") not in set(sequence_ids):
            issues.append(ScriptIssue(102, "scenes", "UNKNOWN_SEQUENCE_REFERENCE", "Every scene must reference a declared sequence"))
    for field, number, key in (("scene_drafts", 103, "scene_id"), ("dialogue", 109, "scene_id"),
                               ("sound_events", 114, "scene_id"), ("music_events", 115, "scene_id")):
        values = payload.get(field, [])
        if isinstance(values, list) and any(isinstance(x, Mapping) and x.get(key) not in known for x in values):
            issues.append(ScriptIssue(number, field, "UNKNOWN_SCENE_REFERENCE", "Every scene reference must resolve to a declared scene"))
    for field, number in (("scene_settings", 104), ("scene_participants", 105), ("scene_goals", 106),
                          ("scene_conflicts", 107), ("action_reaction_beats", 108), ("stage_directions", 111)):
        values = payload.get(field)
        if isinstance(values, Mapping) and any(k not in known for k in values):
            issues.append(ScriptIssue(number, field, "UNKNOWN_SCENE_REFERENCE", "Map keys must reference declared scene IDs"))
    for transition in payload.get("transitions", []) if isinstance(payload.get("transitions", []), list) else []:
        if isinstance(transition, Mapping) and (transition.get("from_scene") not in known or transition.get("to_scene") not in known):
            issues.append(ScriptIssue(113, "transitions", "UNKNOWN_SCENE_REFERENCE", "Transition endpoints must reference declared scenes"))
    timing = payload.get("scene_timing_review")
    if isinstance(timing, Mapping) and isinstance(timing.get("scene_durations_seconds"), Mapping):
        durations = timing["scene_durations_seconds"]
        if set(durations) != known:
            issues.append(ScriptIssue(116, "scene_timing_review", "TIMING_COVERAGE_MISMATCH", "Every scene must have exactly one duration entry"))
        elif isinstance(timing.get("total_duration_seconds"), (int, float)):
            if abs(sum(durations.values()) - timing["total_duration_seconds"]) > 0.05:
                issues.append(ScriptIssue(116, "scene_timing_review", "TOTAL_DURATION_MISMATCH", "Total duration must equal the sum of scene durations"))
    reviews = ("dialogue_naturalness_review", "pronunciation_review", "action_logic_review",
               "dramatic_effectiveness_review", "character_voice_review", "age_suitability_review")
    for field in reviews:
        review = payload.get(field)
        if isinstance(review, Mapping) and review.get("result") != "pass":
            number = next(n for n, _, f, _ in CONTRACTS if f == field)
            issues.append(ScriptIssue(number, field, "REVIEW_NOT_PASSED", "All screenplay reviews must pass before approval"))
    approval = payload.get("approval")
    if isinstance(approval, Mapping) and approval.get("approved") is True:
        failed = [f for f in reviews if not isinstance(payload.get(f), Mapping) or payload[f].get("result") != "pass"]
        if failed:
            issues.append(ScriptIssue(125, "approval", "APPROVAL_WITH_FAILED_REVIEWS",
                                      f"Cannot approve with unresolved reviews: {', '.join(failed)}"))
    return issues

def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)

def build_script_package(payload: Mapping[str, Any], *, story_package_sha256: str) -> dict[str, Any]:
    issues = validate_script_inputs(payload)
    if not _text(story_package_sha256) or len(story_package_sha256) != 64 \
            or any(c not in "0123456789abcdef" for c in story_package_sha256.lower()):
        issues.append(ScriptIssue(125, "story_package_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                  "A valid SHA-256 reference to the approved Stage 04 Story Package is required"))
    approval = payload.get("approval", {})
    approved = isinstance(approval, Mapping) and approval.get("approved") is True
    status = "NEEDS_INPUT" if issues else ("APPROVED_FOR_SCRIPT_BREAKDOWN" if approved else "HUMAN_APPROVAL_REQUIRED")
    body = {
        "artifact_type": "GENESIS_SCRIPT_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [n for n, *_ in CONTRACTS],
        "upstream": {"stage": 4, "story_package_sha256": story_package_sha256},
        "payload": dict(payload),
        "validation_issues": [i.__dict__ for i in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
