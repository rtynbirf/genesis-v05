#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-001: classify a series/project separately from its episode units."""
from __future__ import annotations
import argparse, json, sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-001"
VERSION = "1.1.0"
TYPES = {
    "FEATURE_ANIMATION": "Полнометражный мультфильм",
    "SHORT_ANIMATION": "Короткометражный мультфильм",
    "ANIMATED_SERIES": "Мультсериал",
    "SERIES_EPISODE": "Эпизод сериала",
    "EDUCATIONAL_VIDEO": "Образовательное видео",
    "COMMERCIAL": "Рекламный ролик",
    "MUSIC_VIDEO": "Музыкальный клип",
    "EXPLAINER": "Объясняющее видео",
    "SOCIAL_VIDEO": "Видео для социальных сетей",
    "OTHER": "Иной формат",
}
MEDIUMS = {"ANIMATION_2D", "ANIMATION_3D", "STOP_MOTION", "LIVE_ACTION", "MOTION_GRAPHICS", "HYBRID", "MIXED_MEDIA", "UNDECIDED"}
DISTRIBUTIONS = {"CINEMA", "TV", "YOUTUBE", "STREAMING", "SOCIAL", "INTERNAL", "FESTIVAL", "MULTI_PLATFORM", "UNDECIDED"}
SCOPES = {"PROJECT", "SERIES", "EPISODE", "STANDALONE"}
COUNT_POLICIES = {"FIXED", "OPEN_ENDED", "UNSPECIFIED"}

@dataclass
class Result:
    item_id: str
    algorithm_version: str
    status: str
    project_id: str
    entity_scope: str | None
    work_type: str | None
    work_type_label: str | None
    production_medium: str
    distribution: list[str]
    episodic: bool | None
    is_episode: bool | None
    episode_count: int | None
    season_count: int | None
    episode_count_policy: str | None
    episode_id: str | None
    series_id: str | None
    duration_minutes: float | None
    confidence: float
    reasons: list[str]
    warnings: list[str]
    required_followups: list[str]
    open_profile_fields: list[str]
    requires_human_approval: bool = True
    decision: dict[str, Any] | None = None


def _text(value: Any, name: str, *, optional: bool = False) -> str | None:
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name}: expected non-empty string")
    return value.strip()


def _number(value: Any, name: str, *, integer: bool = False) -> int | float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ValueError(f"{name}: expected a positive number")
    if integer and int(value) != value:
        raise ValueError(f"{name}: expected a positive integer")
    return int(value) if integer else float(value)


def _approval_is_valid(decision: Any) -> bool:
    if not isinstance(decision, dict) or decision.get("status") != "APPROVED":
        return False
    if not isinstance(decision.get("approved_by"), str) or not decision["approved_by"].strip():
        return False
    stamp = decision.get("approved_at")
    if not isinstance(stamp, str) or not stamp.strip():
        return False
    try:
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def classify(brief: dict[str, Any]) -> Result:
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    project_id = _text(brief.get("project_id"), "project_id")

    work_type = brief.get("work_type")
    if work_type is not None:
        work_type = _text(work_type, "work_type").upper()
        if work_type not in TYPES:
            raise ValueError(f"unknown work_type: {work_type}")

    scope = brief.get("entity_scope")
    if scope is not None:
        scope = _text(scope, "entity_scope").upper()
        if scope not in SCOPES:
            raise ValueError(f"unknown entity_scope: {scope}")

    medium = str(brief.get("production_medium", "UNDECIDED")).upper()
    if medium not in MEDIUMS:
        raise ValueError(f"unknown production_medium: {medium}")

    distribution = brief.get("distribution", ["UNDECIDED"])
    distribution = [distribution] if isinstance(distribution, str) else distribution
    if not isinstance(distribution, list) or not distribution or any(not isinstance(x, str) or not x.strip() for x in distribution):
        raise ValueError("distribution must be a non-empty string or array of strings")
    distribution = sorted({x.strip().upper() for x in distribution})
    if set(distribution) - DISTRIBUTIONS:
        raise ValueError(f"unknown distribution values: {sorted(set(distribution) - DISTRIBUTIONS)}")

    duration = _number(brief.get("duration_minutes"), "duration_minutes")
    episodes = _number(brief.get("episode_count"), "episode_count", integer=True)
    seasons = _number(brief.get("season_count"), "season_count", integer=True)
    is_episode = brief.get("is_episode")
    episodic = brief.get("episodic")
    for key, value in (("is_episode", is_episode), ("episodic", episodic)):
        if value is not None and not isinstance(value, bool):
            raise ValueError(f"{key}: expected boolean")

    policy = brief.get("episode_count_policy")
    if policy is not None:
        policy = _text(policy, "episode_count_policy").upper()
        if policy not in COUNT_POLICIES:
            raise ValueError(f"unknown episode_count_policy: {policy}")

    series_id = _text(brief.get("series_id"), "series_id", optional=True)
    episode_id = _text(brief.get("episode_id"), "episode_id", optional=True)
    reasons: list[str] = []
    warnings: list[str] = []
    followups: list[str] = []
    confidence = 0.0

    # Resolve scope first: the parent series must never collapse into one educational episode.
    if scope is None:
        if work_type == "ANIMATED_SERIES":
            scope = "SERIES"
        elif work_type == "SERIES_EPISODE" or is_episode is True:
            scope = "EPISODE"
        elif work_type is not None:
            scope = "STANDALONE"
        elif episodic is True or episodes is not None or seasons is not None:
            scope = "SERIES"
        else:
            scope = "STANDALONE"

    if work_type is not None:
        confidence = 1.0
        reasons.append("work_type explicitly supplied; it is preserved and checked, never silently replaced.")
    elif scope == "SERIES":
        work_type, confidence = "ANIMATED_SERIES", 0.92
        reasons.append("Series scope takes precedence over educational purpose; the parent work is episodic.")
    elif scope == "EPISODE":
        work_type, confidence = "SERIES_EPISODE", 0.92
        reasons.append("Episode scope identifies a child unit of a parent series.")
    else:
        purpose = str(brief.get("primary_purpose", "")).upper()
        mapping = {"EDUCATION": "EDUCATIONAL_VIDEO", "ADVERTISING": "COMMERCIAL", "MUSIC": "MUSIC_VIDEO", "EXPLANATION": "EXPLAINER", "SOCIAL": "SOCIAL_VIDEO"}
        if purpose in mapping:
            work_type, confidence = mapping[purpose], 0.88
            reasons.append(f"Standalone work type inferred from primary_purpose={purpose}.")
        elif duration is not None and duration >= 40 and medium in {"ANIMATION_2D", "ANIMATION_3D", "STOP_MOTION", "HYBRID"}:
            work_type, confidence = "FEATURE_ANIMATION", 0.78
            reasons.append("Duration and animation medium suggest feature animation; human confirmation remains required.")
        elif duration is not None and duration < 40 and medium in {"ANIMATION_2D", "ANIMATION_3D", "STOP_MOTION", "HYBRID"}:
            work_type, confidence = "SHORT_ANIMATION", 0.72
            reasons.append("Duration and animation medium suggest short animation; human confirmation remains required.")
        else:
            work_type, confidence = "OTHER", 0.25
            reasons.append("Insufficient explicit evidence for a more specific standalone type.")

    if scope == "SERIES" and work_type != "ANIMATED_SERIES":
        warnings.append("SERIES scope conflicts with work_type; parent series cannot be represented as a standalone video or episode.")
    if scope == "EPISODE" and work_type != "SERIES_EPISODE":
        warnings.append("EPISODE scope conflicts with work_type; a child episode must be distinguished from its parent series.")
    if scope in {"PROJECT", "STANDALONE"} and work_type in {"ANIMATED_SERIES", "SERIES_EPISODE"}:
        warnings.append("Project scope conflicts with a series/episode work_type; set entity_scope explicitly.")
    if work_type == "ANIMATED_SERIES":
        # A parent series uses its canonical project namespace as its stable series ID.
        series_id = series_id or project_id
        if is_episode is True:
            warnings.append("A parent series cannot simultaneously be marked is_episode=true.")
        if episodic is False:
            warnings.append("ANIMATED_SERIES conflicts with episodic=false.")
        if policy is None:
            policy = "UNSPECIFIED"
        if policy == "OPEN_ENDED" and episodes is not None:
            warnings.append("OPEN_ENDED episode count conflicts with a fixed episode_count value.")
        elif policy == "FIXED" and episodes is None:
            followups.append("Provide episode_count or change episode_count_policy to OPEN_ENDED with evidence.")
        elif policy == "UNSPECIFIED" and episodes is None:
            followups.append("Choose FIXED or OPEN_ENDED episode_count_policy; do not invent a total.")
        if is_episode is None:
            is_episode = False
        if episodic is None:
            episodic = True
    elif work_type == "SERIES_EPISODE":
        if is_episode is False:
            warnings.append("SERIES_EPISODE conflicts with is_episode=false.")
        if episodic is False:
            warnings.append("SERIES_EPISODE conflicts with episodic=false.")
        if not series_id:
            followups.append("Provide the authoritative parent series_id.")
        if not episode_id:
            followups.append("Provide the stable episode_id.")
        is_episode, episodic = True, True
    else:
        if is_episode is True or episodic is True:
            warnings.append("Standalone work_type conflicts with episodic/episode flags.")
        if is_episode is None:
            is_episode = False
        if episodic is None:
            episodic = False

    if work_type == "FEATURE_ANIMATION" and duration is not None and duration < 40:
        warnings.append("Duration is below the project's configured feature-length reference.")
    if work_type == "SHORT_ANIMATION" and duration is not None and duration >= 40:
        warnings.append("Duration reaches the project's configured feature-length reference.")

    open_profile_fields = []
    if medium == "UNDECIDED":
        open_profile_fields.append("production_medium")
    if distribution == ["UNDECIDED"]:
        open_profile_fields.append("distribution")
    if duration is None:
        open_profile_fields.append("duration_minutes")

    if warnings:
        status = "NEEDS_REVIEW"
    elif followups:
        status = "NEEDS_INPUT"
    elif confidence < 0.8:
        status = "NEEDS_REVIEW"
    else:
        status = "READY_FOR_APPROVAL"

    decision = brief.get("decision")
    if decision is not None and not _approval_is_valid(decision):
        warnings.append("Approval record is incomplete or invalid; it cannot lock the work type.")
        if status == "READY_FOR_APPROVAL":
            status = "NEEDS_REVIEW"
    elif _approval_is_valid(decision) and status == "READY_FOR_APPROVAL":
        status = "LOCKED"

    return Result(
        item_id=ITEM_ID, algorithm_version=VERSION, status=status, project_id=project_id,
        entity_scope=scope, work_type=work_type, work_type_label=TYPES.get(work_type),
        production_medium=medium, distribution=distribution, episodic=episodic,
        is_episode=is_episode, episode_count=episodes, season_count=seasons,
        episode_count_policy=policy, episode_id=episode_id, series_id=series_id,
        duration_minutes=duration, confidence=round(confidence, 2), reasons=reasons,
        warnings=warnings, required_followups=followups,
        open_profile_fields=open_profile_fields, requires_human_approval=True,
        decision=decision if status == "LOCKED" else None,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = json.dumps(asdict(classify(json.loads(args.brief.read_text(encoding="utf-8")))), ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(result, encoding="utf-8")
        else:
            sys.stdout.write(result)
        return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL", "LOCKED"} else 2
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
