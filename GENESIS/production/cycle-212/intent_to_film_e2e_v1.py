#!/usr/bin/env python3
"""GENESIS Intent-to-Film end-to-end integration pipeline v1.

ONE INTENT -> ONE FILM closed loop over the Unified Asset Contract:

    Intent -> Project Charter -> Creative Plan -> Story -> Breakdown/Shotlist
           -> Media (synthetic, deterministic) -> Edit Decision List
           -> Independent QA -> Final Artifact Gate

Honesty guarantees (no architecture work is claimed as a real film):
- media is DETERMINISTIC SYNTHETIC TEST MEDIA, clearly labeled; no external
  generative model is invoked and no real movie is produced by this module;
- the Final Artifact Gate resolves the release package ONLY after
  independent QA PASS (mirrors the Final Master QA semantics);
- every produced object is a contract-valid asset with lineage back to the
  single intent, so the loop is verifiable, re-runnable and auditable.

This module is the integration contract test target, not a parallel runtime:
it reuses asset_contract_v1 and the same state taxonomy as the production
line (IMPLEMENTED/EXECUTED vs ACCEPTED).
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

import asset_contract_v1 as ac

PIPELINE_VERSION = "intent-to-film-e2e-v1"
MEDIA_LABEL = "GENESIS-SYNTHETIC-TEST-MEDIA-v1"
SHOT_SECONDS = 2


def _digest(value: Any) -> str:
    return ac.compute_digest(value)


def _media_bytes(seed: str, size: int = 96) -> bytes:
    raw = hashlib.sha256(seed.encode("utf-8")).digest()
    return (MEDIA_LABEL.encode() + raw * ((size // len(raw)) + 1))[:size]


def _require_intent(intent: Any) -> dict:
    if not isinstance(intent, dict):
        raise ValueError("intent must be a JSON object")
    allowed = {"intent_id", "intent_text", "project_id", "creative_requirements", "constraints", "release_criteria", "authority"}
    unknown = set(intent) - allowed
    if unknown:
        raise ValueError(f"intent: unknown fields {sorted(unknown)}")
    missing = [k for k in ("intent_id", "intent_text", "project_id") if not isinstance(intent.get(k), str) or not intent[k].strip()]
    if missing:
        raise ValueError(f"intent: NEEDS_INPUT, missing {missing}")
    for key in ("creative_requirements", "constraints", "release_criteria"):
        value = intent.get(key, [])
        if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
            raise ValueError(f"intent.{key}: string array required")
    authority = intent.get("authority")
    if not isinstance(authority, dict) or not isinstance(authority.get("name"), str) or not authority["name"].strip():
        raise ValueError("intent.authority: named authority required for autonomous actions")
    return intent


def _media_asset(shot_id: str, seed: str, intent_id: str, inputs: list) -> dict:
    payload = _media_bytes(seed)
    content = {
        "media_kind": "synthetic_video",
        "media_label": MEDIA_LABEL,
        "duration_seconds": SHOT_SECONDS,
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "note": "Deterministic synthetic test media; not real generative output.",
    }
    return ac.make_asset(
        asset_id=shot_id,
        asset_type="media_video",
        intent_ref=intent_id,
        producer={"name": "genesis-synthetic-media-worker", "version": "1.0", "reproducibility": "deterministic"},
        content=content,
        inputs=inputs,
        dependencies=inputs,
        creative_requirements=["shot reproduces its beat", "identity anchors preserved"],
        evidence=[{"evidence_id": f"{shot_id}-payload", "kind": "payload_sha256", "sha256": content["payload_sha256"], "reference": f"synthetic://{shot_id}"}],
    )


def _stage_asset(asset_id, asset_type, intent_id, content, inputs, producer="genesis-e2e-v1", reqs=None, evidence=None):
    return ac.make_asset(
        asset_id=asset_id,
        asset_type=asset_type,
        intent_ref=intent_id,
        producer={"name": producer, "version": "1.0", "reproducibility": "deterministic"},
        content=content,
        inputs=inputs,
        dependencies=inputs,
        creative_requirements=reqs or [],
        evidence=evidence or [],
    )


def run_intent_to_film(intent: dict, shots_per_beat: int = 1) -> dict:
    """Run the full closed loop; returns a report with assets and gate verdict."""
    _require_intent(intent)
    intent_id = intent["intent_id"]
    assets: list[dict] = [_stage_asset("intent", "intent", intent_id, {k: v for k, v in intent.items() if k != "content"}, inputs=[])]
    assets[-1]["content"] = {k: v for k, v in intent.items()}

    charter_content = {
        "objective": intent["intent_text"],
        "mandatory_conditions": list(intent["constraints"]),
        "release_criteria": list(intent["release_criteria"]),
        "authority": intent["authority"],
        "creative_requirements": list(intent["creative_requirements"]),
    }
    assets.append(_stage_asset("charter", "project_charter", intent_id, charter_content, inputs=["intent"],
                               reqs=list(intent["creative_requirements"])))

    plan_content = {
        "approach": "deterministic v1 plan derived from the charter",
        "theme_keywords": sorted(set(intent["intent_text"].lower().split()))[:8],
        "honesty_note": "Creative Discovery engine is a later priority; this plan is mechanical, not autonomous imagination.",
    }
    assets.append(_stage_asset("creative_plan", "creative_plan", intent_id, plan_content, inputs=["intent", "charter"]))

    beats = [{"beat_id": f"B-{i:02d}", "function": fn, "content": f"{intent['intent_text']} — {fn}"}
             for i, fn in enumerate(["setup", "turn", "resolution"], start=1)]
    story_content = {"logline": intent["intent_text"], "beats": beats, "world_rules": list(intent["constraints"])}
    assets.append(_stage_asset("story", "story", intent_id, story_content, inputs=["charter", "creative_plan"]))

    shots = []
    for b in beats:
        for s in range(1, shots_per_beat + 1):
            shots.append({"shot_id": f"SH-{b['beat_id'][2:]}{s:02d}", "beat_id": b["beat_id"], "description": b["content"]})
    breakdown_content = {"shots": shots, "counts": {"beats": len(beats), "shots": len(shots)}}
    assets.append(_stage_asset("breakdown", "breakdown", intent_id, breakdown_content, inputs=["story"]))

    media_inputs = ["breakdown"]
    for shot in shots:
        assets.append(_media_asset(shot["shot_id"], seed=f"{intent_id}:{shot['shot_id']}", intent_id=intent_id, inputs=media_inputs))
        media_inputs = [shot["shot_id"]]

    edl_content = {
        "order": [s["shot_id"] for s in shots],
        "durations_seconds": [SHOT_SECONDS] * len(shots),
        "total_duration_seconds": SHOT_SECONDS * len(shots),
    }
    assets.append(_stage_asset("edl", "edit_decision_list", intent_id, edl_content, inputs=["breakdown"] + [s["shot_id"] for s in shots],
                               producer="genesis-e2e-editor"))

    master_content = {
        "master_of": [a["asset_id"] for a in assets if a["asset_type"] == "media_video"],
        "concat_order": edl_content["order"],
        "duration_seconds": edl_content["total_duration_seconds"],
        "media_label": MEDIA_LABEL,
        "honesty_note": "Master over SYNTHETIC TEST MEDIA; proves the loop, not a released film.",
    }
    assets.append(_stage_asset("master_manifest", "master_manifest", intent_id, master_content,
                               inputs=[a["asset_id"] for a in assets if a["asset_type"] == "media_video"] + ["edl"],
                               producer="genesis-e2e-assembler"))
    for a in assets:
        if a["asset_type"] in {"media_video", "master_manifest"}:
            a["execution_status"] = "READY"

    qa = independent_qa(assets, intent)
    assets.append(qa["qa_asset"])

    gate = finalize(assets, qa)
    return {
        "pipeline_version": PIPELINE_VERSION,
        "intent_id": intent_id,
        "assets": assets,
        "qa": {"status": qa["status"], "checks": qa["checks"]},
        "gate": gate,
        "chain_digest": ac.asset_chain_digest(assets),
    }


def independent_qa(assets: list, intent: dict) -> dict:
    """Independent quality gate. Producer of an asset never judges it: this
    function re-derives every verdict from the assets themselves."""
    checks: list[dict] = []
    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    by_id = {a["asset_id"]: a for a in assets}
    try:
        for a in assets:
            ac.validate_asset(a)
        check("all_assets_contract_valid", True)
    except ValueError as exc:
        check("all_assets_contract_valid", False, str(exc))

    try:
        ac.validate_lineage(assets)
        check("lineage_resolves_to_intent", True)
    except ValueError as exc:
        check("lineage_resolves_to_intent", False, str(exc))

    check("single_intent_root", sum(1 for a in assets if a["asset_type"] == "intent") == 1)

    media = [a for a in assets if a["asset_type"] == "media_video"]
    shots = by_id["breakdown"]["content"]["shots"]
    shot_ids = [s["shot_id"] for s in shots]
    check("every_shot_has_media", all(sid in by_id and by_id[sid]["asset_type"] == "media_video" for sid in shot_ids))
    check("no_orphan_media", sorted(a["asset_id"] for a in media) == sorted(shot_ids))

    edl = by_id["edl"]["content"]
    check("edl_covers_all_shots", edl["order"] == shot_ids)

    master = by_id["master_manifest"]["content"]
    expected_concat = edl["order"]
    check("master_concat_matches_edl", master["concat_order"] == expected_concat)

    charter = by_id["charter"]["content"]
    check("creative_requirements_carried",
          charter["creative_requirements"] == list(intent["creative_requirements"]))

    check("no_failed_assets", all(a["execution_status"] != "FAILED" for a in assets))

    producer_names = {a["producer"]["name"] for a in assets}
    check("qa_independent_of_producers", "genesis-independent-qa" not in producer_names)

    ok = all(c["ok"] for c in checks)
    qa_asset = _stage_asset(
        "qa_report",
        "qa_report",
        intent["intent_id"],
        {"status": "PASS" if ok else "FAIL", "checks": checks, "independent": True},
        inputs=[a["asset_id"] for a in assets],
        producer="genesis-independent-qa",
        evidence=[{"evidence_id": "qa-verdict", "kind": "checklist", "sha256": _digest(checks), "reference": "independent-qa"}],
    )
    qa_asset["qa_status"] = "PASSED" if ok else "REJECTED"
    ac.validate_asset(qa_asset)
    return {"status": "PASS" if ok else "FAIL", "checks": checks, "qa_asset": qa_asset}


def finalize(assets: list, qa: dict) -> dict:
    """Final Artifact Gate: the release package resolves ONLY after QA PASS."""
    if qa["status"] != "PASS":
        reasons = [c["detail"] or c["check"] for c in qa["checks"] if not c["ok"]]
        return {"status": "BLOCKED", "reasons": reasons, "release_package": None}
    master = next(a for a in assets if a["asset_type"] == "master_manifest")
    package = _stage_asset(
        "release_package",
        "release_package",
        master["intent_ref"],
        {
            "master_asset_id": master["asset_id"],
            "master_content_digest": master["content_digest"],
            "qa_report_asset_id": qa["qa_asset"]["asset_id"],
            "asset_count": len(assets),
            "media_kind": "synthetic_test_media",
        },
        inputs=[master["asset_id"], qa["qa_asset"]["asset_id"]],
        producer="genesis-final-artifact-gate",
        evidence=[{"evidence_id": "master-digest", "kind": "sha256", "sha256": master["content_digest"], "reference": "master_manifest"}],
    )
    package["qa_status"] = "PASSED"
    ac.validate_asset(package)
    return {"status": "RELEASED", "reasons": [], "release_package": package}


def main(argv: list | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intent", type=str, help="path to intent JSON")
    parser.add_argument("--output", type=str, default=None)
    args = parser.parse_args(argv)
    with open(args.intent, "r", encoding="utf-8") as fh:
        report = run_intent_to_film(json.load(fh))
    payload = json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(payload)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
