"""Stage 04 — story structure and dramatic development (items 070–098).

Builds a structured Story Package from approved concept inputs. It checks story
causality, character motivation/arcs, continuity, age suitability and deliverables.
Human approval remains an explicit gate.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping

CONTRACTS = [
    (70, "Формирование общей структуры истории.", "story_structure", "mapping"),
    (71, "Определение начала, развития, кульминации и завершения.", "dramatic_beats", "four_beats"),
    (72, "Определение драматургического конфликта.", "dramatic_conflict", "text"),
    (73, "Формирование причинно-следственной логики.", "causal_chain", "causal_list"),
    (74, "Разработка сюжетной линии.", "main_plot", "plot_list"),
    (75, "Разработка дополнительных сюжетных линий.", "subplot_lines", "list_allow_empty"),
    (76, "Определение основных событий.", "key_events", "event_list"),
    (77, "Определение поворотных точек.", "turning_points", "id_list"),
    (78, "Разработка драматургических поворотов.", "dramatic_reversals", "id_list"),
    (79, "Определение ставок и последствий действий героев.", "stakes_and_consequences", "mapping"),
    (80, "Формирование эмоциональной дуги произведения.", "emotional_arc", "arc"),
    (81, "Формирование эмоциональных дуг персонажей.", "character_emotional_arcs", "character_arcs"),
    (82, "Разработка арок развития персонажей.", "character_development_arcs", "character_arcs"),
    (83, "Определение мотивации каждого персонажа.", "character_motivations", "character_map"),
    (84, "Определение целей и препятствий персонажей.", "character_goals_obstacles", "character_map"),
    (85, "Определение отношений между персонажами.", "character_relationships", "relationship_list"),
    (86, "Разработка комедийных, драматических и эмоциональных моментов.", "emotional_moments", "moment_list"),
    (87, "Разработка визуальных гэков и физических комедийных сцен.", "visual_gags", "list_allow_empty"),
    (88, "Определение темпа повествования.", "narrative_pacing", "mapping"),
    (89, "Распределение напряжения и эмоциональных пауз.", "tension_and_pauses", "sequence"),
    (90, "Проверка логики событий.", "logic_review", "review"),
    (91, "Проверка непрерывности истории.", "continuity_review", "review"),
    (92, "Проверка понятности повествования без избыточных объяснений.", "clarity_review", "review"),
    (93, "Проверка возрастной уместности.", "age_suitability_review", "review"),
    (94, "Проверка отсутствия противоречий.", "contradiction_review", "review"),
    (95, "Создание Story Outline.", "story_outline", "text"),
    (96, "Создание Treatment.", "treatment", "text"),
    (97, "Создание Story Bible.", "story_bible", "mapping"),
    (98, "Утверждение драматургической структуры.", "approval", "approval"),
]

@dataclass(frozen=True)
class StoryIssue:
    source_number: int
    field: str
    code: str
    message: str

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def _mapping(v: Any) -> bool:
    return isinstance(v, Mapping) and bool(v)

def _valid(kind: str, v: Any) -> bool:
    if kind == "text":
        return _text(v)
    if kind == "mapping":
        return _mapping(v)
    if kind == "four_beats":
        return isinstance(v, Mapping) and all(_text(v.get(k)) for k in ("beginning", "development", "climax", "ending"))
    if kind == "causal_list":
        return isinstance(v, list) and bool(v) and all(
            isinstance(x, Mapping) and _text(x.get("cause")) and _text(x.get("effect"))
            and _text(x.get("event_id")) for x in v)
    if kind == "plot_list":
        return isinstance(v, list) and bool(v) and all(
            isinstance(x, Mapping) and _text(x.get("plot_id")) and _text(x.get("description"))
            and isinstance(x.get("event_ids"), list) and bool(x["event_ids"]) for x in v)
    if kind == "list_allow_empty":
        return isinstance(v, list) and all(_text(x) or isinstance(x, Mapping) for x in v)
    if kind == "event_list":
        return isinstance(v, list) and bool(v) and all(
            isinstance(x, Mapping) and _text(x.get("event_id")) and _text(x.get("description"))
            and isinstance(x.get("sequence"), int) and x["sequence"] > 0
            and isinstance(x.get("consequence"), str) and bool(x["consequence"].strip()) for x in v)
    if kind == "id_list":
        return isinstance(v, list) and all(_text(x) for x in v) and len(v) == len(set(v))
    if kind == "arc":
        return isinstance(v, Mapping) and all(_text(v.get(k)) for k in ("start_state", "change", "end_state"))
    if kind == "character_arcs":
        return isinstance(v, Mapping) and bool(v) and all(
            _text(k) and isinstance(x, Mapping) and _text(x.get("starting_state"))
            and _text(x.get("change")) and _text(x.get("ending_state")) for k, x in v.items())
    if kind == "character_map":
        return isinstance(v, Mapping) and bool(v) and all(
            _text(k) and ( _text(x) if isinstance(x, str) else _mapping(x)) for k, x in v.items())
    if kind == "relationship_list":
        return isinstance(v, list) and all(
            isinstance(x, Mapping) and _text(x.get("character_a"))
            and _text(x.get("character_b")) and _text(x.get("dynamic")) for x in v)
    if kind == "moment_list":
        return isinstance(v, list) and all(
            isinstance(x, Mapping) and x.get("type") in {"comedy", "drama", "emotion"}
            and _text(x.get("description")) for x in v)
    if kind == "sequence":
        return isinstance(v, list) and bool(v) and all(
            isinstance(x, Mapping) and _text(x.get("event_id"))
            and x.get("tension") in {"low", "medium", "high"}
            and isinstance(x.get("pause_seconds", 0), (int, float))
            and x.get("pause_seconds", 0) >= 0 for x in v)
    if kind == "review":
        return isinstance(v, Mapping) and v.get("result") in {"pass", "revise", "fail"} and _text(v.get("reviewer")) and _text(v.get("notes"))
    if kind == "approval":
        return isinstance(v, Mapping) and v.get("approved") in (True, False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(f"unknown story contract kind: {kind}")

def validate_story_inputs(payload: Mapping[str, Any]) -> list[StoryIssue]:
    issues: list[StoryIssue] = []
    for number, title, field, kind in CONTRACTS:
        if field not in payload:
            issues.append(StoryIssue(number, field, "MISSING", f"Missing source item {number}: {title}"))
        elif not _valid(kind, payload[field]):
            issues.append(StoryIssue(number, field, "INVALID", f"Invalid story input for source item {number}: {title}"))

    events = payload.get("key_events", [])
    event_ids = [e.get("event_id") for e in events if isinstance(e, Mapping)]
    if isinstance(events, list) and len(event_ids) != len(set(event_ids)):
        issues.append(StoryIssue(76, "key_events", "DUPLICATE_EVENT_ID", "Key event IDs must be unique"))
    known = set(event_ids)
    for field, number in (("turning_points", 77), ("dramatic_reversals", 78)):
        refs = payload.get(field, [])
        if isinstance(refs, list) and any(ref not in known for ref in refs):
            issues.append(StoryIssue(number, field, "UNKNOWN_EVENT_REFERENCE", "Every referenced event must exist in key_events"))
    for item in payload.get("causal_chain", []) if isinstance(payload.get("causal_chain", []), list) else []:
        if isinstance(item, Mapping) and item.get("event_id") not in known:
            issues.append(StoryIssue(73, "causal_chain", "UNKNOWN_EVENT_REFERENCE", "Causal chain references an unknown event"))
    for item in payload.get("main_plot", []) if isinstance(payload.get("main_plot", []), list) else []:
        if isinstance(item, Mapping) and any(ref not in known for ref in item.get("event_ids", [])):
            issues.append(StoryIssue(74, "main_plot", "UNKNOWN_EVENT_REFERENCE", "Plotline references an unknown event"))
    if isinstance(payload.get("key_events"), list):
        seq = [e.get("sequence") for e in events if isinstance(e, Mapping) and isinstance(e.get("sequence"), int)]
        if len(seq) != len(set(seq)):
            issues.append(StoryIssue(76, "key_events", "DUPLICATE_SEQUENCE", "Event sequence numbers must be unique"))
    for field, number in (("logic_review", 90), ("continuity_review", 91), ("clarity_review", 92),
                          ("age_suitability_review", 93), ("contradiction_review", 94)):
        review = payload.get(field)
        if isinstance(review, Mapping) and review.get("result") != "pass":
            issues.append(StoryIssue(number, field, "REVIEW_NOT_PASSED", "All story reviews must pass before approval"))
    approval = payload.get("approval")
    if isinstance(approval, Mapping) and approval.get("approved") is True:
        failed = [f for f in ("logic_review", "continuity_review", "clarity_review", "age_suitability_review", "contradiction_review")
                  if not isinstance(payload.get(f), Mapping) or payload[f].get("result") != "pass"]
        if failed:
            issues.append(StoryIssue(98, "approval", "APPROVAL_WITH_FAILED_REVIEWS", f"Cannot approve with unresolved reviews: {', '.join(failed)}"))
    return issues

def _canonical(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)

def build_story_package(payload: Mapping[str, Any], *, concept_package_sha256: str) -> dict[str, Any]:
    issues = validate_story_inputs(payload)
    if not _text(concept_package_sha256) or len(concept_package_sha256) != 64:
        issues.append(StoryIssue(98, "concept_package_sha256", "INVALID_UPSTREAM_EVIDENCE",
                                 "A SHA-256 reference to the approved Stage 03 Concept Package is required"))
    approval = payload.get("approval", {})
    approved = isinstance(approval, Mapping) and approval.get("approved") is True
    status = "NEEDS_INPUT" if issues else ("APPROVED_FOR_SCRIPT_DEVELOPMENT" if approved else "HUMAN_APPROVAL_REQUIRED")
    body = {
        "artifact_type": "GENESIS_STORY_PACKAGE",
        "schema_version": "1.0.0",
        "source_items": [n for n, *_ in CONTRACTS],
        "upstream": {"stage": 3, "concept_package_sha256": concept_package_sha256},
        "payload": dict(payload),
        "validation_issues": [i.__dict__ for i in issues],
        "status": status,
    }
    body["sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body
