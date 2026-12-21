"""WP01 / GEN-PROD-070 — adaptive story-structure compiler.

The legacy four-phase profile remains supported, but no single dramatic
structure is mandatory. This module validates an authored story spine; it
does not invent story content or approve creative decisions.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any

SOURCE_ID = 70
SOURCE_TITLE = "Формирование общей структуры истории."
ALGORITHM_VERSION = "2.0.0"

# Backward-compatible profile, not a universal requirement.
DEFAULT_PHASE_ORDER = ("beginning", "development", "climax", "resolution")
REQUIRED_PHASES = DEFAULT_PHASE_ORDER  # compatibility for existing callers/tests
REQUIRED_FIELDS = (
    "project_id", "concept_id", "concept_package_ref", "version",
    "prepared_by", "prepared_on", "target_duration_seconds", "phases",
    "beats", "human_review",
)
MAX_PHASES = 24
MAX_BEATS = 120
MAX_RETRIES = 2


@dataclass(frozen=True)
class StoryStructureResult:
    source_id: int
    source_title: str
    algorithm_version: str
    status: str
    structure: dict[str, Any]
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    output_sha256: str


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_list(value: Any) -> bool:
    return isinstance(value, list) and all(_nonempty_string(x) for x in value)


def compile_story_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Validate a versioned story spine without imposing a fixed act formula.

    `beats.order` is the order in which the audience encounters beats.
    Optional `story_time_order` records chronology inside the story world and
    may differ, allowing flashbacks, parallel timelines and nonlinear forms.
    Optional `causal_parent_beat_ids` records declared causal dependencies;
    it is not inferred from adjacency or presentation order.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")

    for key in REQUIRED_FIELDS:
        if key not in data:
            errors.append(f"{key} is required")

    for key in (
        "project_id", "concept_id", "concept_package_ref", "version",
        "prepared_by", "prepared_on",
    ):
        if not _nonempty_string(data.get(key)):
            errors.append(f"{key} must be a non-empty string")

    duration = data.get("target_duration_seconds")
    if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
        errors.append("target_duration_seconds must be a positive integer")

    phases = data.get("phases")
    if not isinstance(phases, dict) or not phases:
        errors.append("phases must be a non-empty object")
        phases = {}
    if len(phases) > MAX_PHASES:
        errors.append(f"phases exceeds maximum of {MAX_PHASES}")
    if any(not _nonempty_string(name) for name in phases):
        errors.append("phase IDs must be non-empty strings")

    raw_phase_order = data.get("phase_order")
    if raw_phase_order is None and set(phases) == set(DEFAULT_PHASE_ORDER):
        phase_order = list(DEFAULT_PHASE_ORDER)
        structure_profile = data.get("structure_profile", "legacy_four_phase")
        structure_rationale = data.get(
            "structure_rationale",
            "Backward-compatible four-phase profile; not a universal structure.",
        )
    else:
        phase_order = raw_phase_order
        structure_profile = data.get("structure_profile", "custom")
        structure_rationale = data.get("structure_rationale")

    if not _string_list(phase_order) or not phase_order:
        errors.append("phase_order must be a non-empty ordered list of phase IDs")
        phase_order = []
    elif len(phase_order) != len(set(phase_order)):
        errors.append("phase_order must not contain duplicate phase IDs")
    elif set(phase_order) != set(phases):
        errors.append("phase_order must contain every phase ID exactly once")

    if not _nonempty_string(structure_profile):
        errors.append("structure_profile must be a non-empty string")
        structure_profile = "unknown"
    if not _nonempty_string(structure_rationale):
        errors.append("structure_rationale must explain why this form fits the story")
        structure_rationale = ""

    for name in phase_order:
        phase = phases.get(name)
        if not isinstance(phase, dict):
            errors.append(f"phases.{name} must be an object")
            continue
        for key in ("summary", "dramatic_function", "entry_state", "exit_state"):
            if not _nonempty_string(phase.get(key)):
                errors.append(f"phases.{name}.{key} is required")
        refs = phase.get("evidence_refs")
        if not _string_list(refs) or not refs:
            errors.append(f"phases.{name}.evidence_refs must be a non-empty list")

    beats = data.get("beats")
    if not isinstance(beats, list) or not beats:
        errors.append("beats must be a non-empty list")
        beats = []
    if len(beats) > MAX_BEATS:
        errors.append(f"beats exceeds maximum of {MAX_BEATS}")

    beat_ids: set[str] = set()
    previous_order = 0
    allocated = 0
    present_phases: set[str] = set()
    causal_parents: dict[str, list[str]] = {}

    for index, beat in enumerate(beats):
        if not isinstance(beat, dict):
            errors.append(f"beats[{index}] must be an object")
            continue

        for key in ("beat_id", "phase", "title", "description", "dramatic_function", "owner_id"):
            if not _nonempty_string(beat.get(key)):
                errors.append(f"beats[{index}].{key} is required")

        beat_id = beat.get("beat_id")
        if _nonempty_string(beat_id):
            if beat_id in beat_ids:
                errors.append(f"duplicate beat_id: {beat_id}")
            beat_ids.add(beat_id)

        phase_id = beat.get("phase")
        if not _nonempty_string(phase_id) or phase_id not in phases:
            errors.append(f"beats[{index}].phase must reference a declared phase")
        else:
            present_phases.add(phase_id)

        order = beat.get("order")
        if not isinstance(order, int) or isinstance(order, bool) or order <= previous_order:
            errors.append(f"beats[{index}].order must be a strictly increasing positive integer")
        else:
            previous_order = order

        seconds = beat.get("duration_seconds")
        if not isinstance(seconds, int) or isinstance(seconds, bool) or seconds < 0:
            errors.append(f"beats[{index}].duration_seconds must be a non-negative integer")
        else:
            allocated += seconds

        refs = beat.get("evidence_refs")
        if not _string_list(refs) or not refs:
            errors.append(f"beats[{index}].evidence_refs must be a non-empty list")
        if not isinstance(beat.get("character_ids"), list):
            errors.append(f"beats[{index}].character_ids must be a list")

        story_time_order = beat.get("story_time_order")
        if story_time_order is not None and (
            not isinstance(story_time_order, int)
            or isinstance(story_time_order, bool)
            or story_time_order < 0
        ):
            errors.append(f"beats[{index}].story_time_order must be a non-negative integer when supplied")

        parents = beat.get("causal_parent_beat_ids", [])
        if not _string_list(parents):
            errors.append(f"beats[{index}].causal_parent_beat_ids must be a list of beat IDs")
        elif _nonempty_string(beat_id):
            if beat_id in parents:
                errors.append(f"beats[{index}] cannot be its own causal parent")
            if len(parents) != len(set(parents)):
                errors.append(f"beats[{index}].causal_parent_beat_ids must be unique")
            causal_parents[beat_id] = parents

    if isinstance(duration, int) and not isinstance(duration, bool) and duration > 0:
        if allocated > duration:
            errors.append("beat durations exceed target_duration_seconds")
        elif allocated < duration:
            warnings.append(f"{duration - allocated} seconds remain unallocated")

    missing_beats = [phase_id for phase_id in phase_order if phase_id not in present_phases]
    if missing_beats:
        errors.append("at least one beat required in each declared phase: " + ", ".join(missing_beats))

    for beat_id, parents in causal_parents.items():
        unknown = [parent for parent in parents if parent not in beat_ids]
        if unknown:
            errors.append(f"{beat_id}: unknown causal parent beat IDs: {', '.join(unknown)}")

    review = data.get("human_review")
    if not isinstance(review, dict):
        errors.append("human_review must be an object")
        review = {}
    if review.get("status") not in {"not_reviewed", "revise", "approved"}:
        errors.append("human_review.status must be not_reviewed, revise or approved")
    if review.get("status") == "approved":
        for key in ("reviewer_id", "decision_ref", "reviewed_at"):
            if not _nonempty_string(review.get(key)):
                errors.append(f"human_review.{key} required for approval")
    if review.get("status") == "revise":
        warnings.append("human review requests revision")

    source_refs = data.get("source_refs", [])
    if not _string_list(source_refs):
        errors.append("source_refs must be a list of non-empty strings")

    structure = {
        "project_id": data.get("project_id"),
        "concept_id": data.get("concept_id"),
        "concept_package_ref": data.get("concept_package_ref"),
        "version": data.get("version"),
        "target_duration_seconds": duration,
        "structure_profile": structure_profile,
        "structure_rationale": structure_rationale,
        "phase_order": phase_order,
        "phases": phases,
        "beats": beats,
        "source_refs": source_refs,
        "human_review": review,
    }
    status = "BLOCKED_WITH_EVIDENCE" if errors else (
        "HUMAN_APPROVAL_REQUIRED" if review.get("status") != "approved" else "IMPLEMENTED"
    )
    result = {
        "source_id": SOURCE_ID,
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "status": status,
        "structure": structure,
        "errors": errors,
        "warnings": warnings,
    }
    result["output_sha256"] = _canonical_hash(result)
    return result


def validate_story_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Adapter entry point; no file/network writes, safe to retry."""
    return compile_story_structure(data)
