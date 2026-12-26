#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS 3.0 — Bridge: Living Film Model + Editorial + Director → Runtime.

Does not rewrite Runtime. Builds structured context and IntentSpec payloads
that existing intent_runtime_v08 / planner_v06 can consume.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Optional

from acceptance_contract_v30 import AcceptanceContract, AcceptanceLevel
from creative_director_v30 import CreativeDirector, DirectorReport, Hypothesis
from editorial_state_v30 import EditorialState
from living_film_model_v30 import LivingFilmModel


def shot_worker_context(
    model: LivingFilmModel,
    editorial: EditorialState,
    *,
    shot_id: str,
    track_id: str | None = None,
    frame: int | None = None,
) -> dict[str, Any]:
    """Context every production worker must receive for a shot.

    Combines causal entity state (LFM) with editorial placement (timing).
    """
    lfm_ctx = model.shot_context(shot_id)
    edit_info: dict[str, Any] = {
        "fps": editorial.fps,
        "edit_revision": editorial.snapshot()["revision"],
        "edit_chain_hash": editorial.snapshot()["chain_hash"],
    }

    # locate clip(s) that reference this shot
    clips = []
    for tid, track in editorial.tracks.items():
        if track_id is not None and tid != track_id:
            continue
        for c in track.clips:
            if c.shot_ref == shot_id:
                clips.append({
                    "track_id": tid,
                    "clip_id": c.clip_id,
                    "media_ref": c.media_ref,
                    "timeline": {
                        "start_frame": c.timeline_range.start_frame,
                        "duration_frames": c.timeline_range.duration_frames,
                        "end_frame": c.timeline_range.end_frame(),
                    },
                    "source": {
                        "start_frame": c.source_range.start_frame,
                        "duration_frames": c.source_range.duration_frames,
                    },
                    "fingerprint": c.fingerprint(),
                })

    if frame is not None and track_id is not None:
        hit = editorial.clip_at(track_id, frame)
        edit_info["clip_at_frame"] = None if hit is None else {
            "clip_id": hit.clip_id,
            "shot_ref": hit.shot_ref,
            "media_ref": hit.media_ref,
        }

    ctx = {
        "schema": "GENESIS-SHOT-CONTEXT-3.0",
        "shot_id": shot_id,
        "living_film": lfm_ctx,
        "editorial": edit_info,
        "clips": clips,
    }
    raw = json.dumps(ctx, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    ctx["context_sha256"] = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return ctx


def impact_after_entity_change(
    model: LivingFilmModel,
    editorial: EditorialState,
    changed_entity_keys: list[str],
) -> dict[str, Any]:
    """Unified impact: which shots and which media artifacts are affected."""
    lfm_impact = model.impact_analysis(changed_entity_keys)
    media: list[str] = []
    clip_hits: list[str] = []
    for shot_id in lfm_impact.invalidated_shots:
        for track in editorial.tracks.values():
            for c in track.clips:
                if c.shot_ref == shot_id:
                    clip_hits.append(c.clip_id)
                    if c.media_ref:
                        media.append(c.media_ref)
    return {
        "schema": "GENESIS-IMPACT-3.0",
        "changed_entities": lfm_impact.changed_entities,
        "invalidated_shots": lfm_impact.invalidated_shots,
        "invalidated_clips": sorted(set(clip_hits)),
        "invalidated_media": sorted(set(media)),
        "reasons": lfm_impact.reasons,
    }


def director_to_intent_payload(
    report: DirectorReport,
    *,
    required_outputs: list[str],
    objective: str | None = None,
    max_cost: float | None = None,
    acceptance: AcceptanceContract | None = None,
) -> dict[str, Any]:
    """Compile selected hypothesis into IntentSpec-compatible payload
    for intent_runtime_v08.execute_intent.
    """
    if report.blocked or not report.selected:
        return {
            "schema": "GENESIS-DIRECTOR-INTENT-3.0",
            "status": "BLOCKED",
            "intent": None,
            "block_reasons": report.block_reasons or ["no selected hypothesis"],
            "director_report_hash": report.report_hash,
        }

    selected = next(r for r in report.evaluated if r.hypothesis_id == report.selected)
    intent: dict[str, Any] = {
        "intent_id": f"intent_from_{report.selected}",
        "objective": objective or f"Realize selected hypothesis {report.selected}",
        "required_outputs": list(required_outputs),
        "constraints": {},
        "preferences": {
            "selected_hypothesis": report.selected,
            "q_score": selected.q_score,
            "axis_scores": selected.axis_scores,
            "shortlist": report.shortlist,
            "director_report_hash": report.report_hash,
        },
        "acceptance_criteria": {},
    }
    if max_cost is not None:
        intent["constraints"]["max_cost"] = max_cost
    if acceptance is not None:
        intent["acceptance_criteria"] = {
            "contract_id": acceptance.contract_id,
            "contract_fingerprint": acceptance.fingerprint(),
            "levels": [lv.value for lv in acceptance.levels_required],
        }

    return {
        "schema": "GENESIS-DIRECTOR-INTENT-3.0",
        "status": "READY",
        "intent": intent,
        "block_reasons": [],
        "director_report_hash": report.report_hash,
    }


def run_director_then_intent(
    director: CreativeDirector,
    intent_ref: str,
    hypotheses: list[Hypothesis],
    *,
    required_outputs: list[str],
    objective: str | None = None,
    acceptance: AcceptanceContract | None = None,
) -> dict[str, Any]:
    """One call: evaluate hypotheses → IntentSpec payload (or BLOCKED)."""
    report = director.evaluate(intent_ref, hypotheses)
    payload = director_to_intent_payload(
        report,
        required_outputs=required_outputs,
        objective=objective,
        acceptance=acceptance,
    )
    return {
        "director_report": {
            "selected": report.selected,
            "shortlist": report.shortlist,
            "blocked": report.blocked,
            "block_reasons": report.block_reasons,
            "report_hash": report.report_hash,
            "evaluated": [
                {
                    "id": r.hypothesis_id,
                    "q": r.q_score,
                    "ok": r.constraints_ok,
                    "dominated": r.dominated,
                    "selected": r.selected,
                }
                for r in report.evaluated
            ],
        },
        "intent_payload": payload,
    }
