"""WP01 / GEN-PROD-070 — deterministic story-structure compiler.

Source title is preserved verbatim. This module validates a proposed story spine;
it does not invent story content or approve creative decisions.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
import hashlib
import json

SOURCE_ID = 70
SOURCE_TITLE = "Формирование общей структуры истории."
ALGORITHM_VERSION = "1.0.0"
REQUIRED_PHASES = ("beginning", "development", "climax", "resolution")
REQUIRED_FIELDS = ("project_id", "concept_id", "concept_package_ref", "version",
                   "prepared_by", "prepared_on", "target_duration_seconds", "phases",
                   "beats", "human_review")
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
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def compile_story_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Compile and validate a four-phase story spine.

    Inputs are explicit human-authored phase summaries and ordered beats.
    No external side effects occur; repeated calls with the same input are
    idempotent. Retry budget for upstream authoring is zero here; validation
    failures return actionable errors and never auto-rewrite creative content.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for key in REQUIRED_FIELDS:
        if key not in data:
            errors.append(f"{key} is required")
    for key in ("project_id", "concept_id", "concept_package_ref", "version",
                "prepared_by", "prepared_on"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"{key} must be a non-empty string")
    duration = data.get("target_duration_seconds")
    if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
        errors.append("target_duration_seconds must be a positive integer")
    phases = data.get("phases")
    if not isinstance(phases, dict):
        errors.append("phases must be an object")
        phases = {}
    if set(phases) != set(REQUIRED_PHASES):
        errors.append("phases must contain exactly beginning, development, climax, resolution")
    phase_order = []
    for name in REQUIRED_PHASES:
        phase = phases.get(name)
        if not isinstance(phase, dict):
            errors.append(f"phases.{name} must be an object")
            continue
        for key in ("summary", "dramatic_function", "entry_state", "exit_state"):
            if not isinstance(phase.get(key), str) or not phase[key].strip():
                errors.append(f"phases.{name}.{key} is required")
        refs = phase.get("evidence_refs")
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            errors.append(f"phases.{name}.evidence_refs must be a non-empty list")
        phase_order.append(name)
    beats = data.get("beats")
    if not isinstance(beats, list) or not beats:
        errors.append("beats must be a non-empty list")
        beats = []
    if len(beats) > MAX_BEATS:
        errors.append(f"beats exceeds maximum of {MAX_BEATS}")
    beat_ids: set[str] = set()
    previous_order = 0
    allocated = 0
    known_phase = set(REQUIRED_PHASES)
    for index, beat in enumerate(beats):
        if not isinstance(beat, dict):
            errors.append(f"beats[{index}] must be an object")
            continue
        for key in ("beat_id", "phase", "title", "description", "dramatic_function", "owner_id"):
            if not isinstance(beat.get(key), str) or not beat[key].strip():
                errors.append(f"beats[{index}].{key} is required")
        beat_id = beat.get("beat_id")
        if isinstance(beat_id, str):
            if beat_id in beat_ids:
                errors.append(f"duplicate beat_id: {beat_id}")
            beat_ids.add(beat_id)
        if beat.get("phase") not in known_phase:
            errors.append(f"beats[{index}].phase is invalid")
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
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            errors.append(f"beats[{index}].evidence_refs must be a non-empty list")
        if not isinstance(beat.get("character_ids"), list):
            errors.append(f"beats[{index}].character_ids must be a list")
    if isinstance(duration, int) and not isinstance(duration, bool) and duration > 0:
        if allocated > duration:
            errors.append("beat durations exceed target_duration_seconds")
        elif allocated < duration:
            warnings.append(f"{duration - allocated} seconds remain unallocated")
    if isinstance(beats, list):
        present = {b.get("phase") for b in beats if isinstance(b, dict)}
        missing = [p for p in REQUIRED_PHASES if p not in present]
        if missing:
            errors.append("at least one beat required in each phase: " + ", ".join(missing))
    review = data.get("human_review")
    if not isinstance(review, dict):
        errors.append("human_review must be an object")
        review = {}
    if review.get("status") not in {"not_reviewed", "revise", "approved"}:
        errors.append("human_review.status must be not_reviewed, revise or approved")
    if review.get("status") == "approved":
        for key in ("reviewer_id", "decision_ref", "reviewed_at"):
            if not isinstance(review.get(key), str) or not review[key].strip():
                errors.append(f"human_review.{key} required for approval")
    if review.get("status") == "revise":
        warnings.append("human review requests revision")
    source_refs = data.get("source_refs", [])
    if not isinstance(source_refs, list) or any(not isinstance(x, str) or not x.strip() for x in source_refs):
        errors.append("source_refs must be a list of non-empty strings")
    structure = {
        "project_id": data.get("project_id"),
        "concept_id": data.get("concept_id"),
        "concept_package_ref": data.get("concept_package_ref"),
        "version": data.get("version"),
        "target_duration_seconds": duration,
        "phases": phases,
        "beats": beats,
        "source_refs": source_refs,
        "human_review": review,
    }
    status = "BLOCKED_WITH_EVIDENCE" if errors else (
        "HUMAN_APPROVAL_REQUIRED" if review.get("status") != "approved" else "IMPLEMENTED"
    )
    result = {
        "source_id": SOURCE_ID, "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION, "status": status,
        "structure": structure, "errors": errors, "warnings": warnings,
    }
    result["output_sha256"] = _canonical_hash(result)
    return result


def validate_story_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Adapter entry point; no file/network writes, safe to retry (budget=2)."""
    return compile_story_structure(data)
