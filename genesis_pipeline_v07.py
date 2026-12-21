#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.7: one manifest-driven Intent -> verified media release run.

The module composes the existing ontology, DAG planner, durable JSON runtime,
binary media store and independent ffprobe QA. Provider commands are explicit;
no shell is used and no provider is silently substituted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

from media_adapters_v07 import (
    BinaryArtifactStore, CommandMediaWorker, StructuralMediaQAWorker,
    image_worker, tts_worker, video_worker,
)
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_sha(value) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _load_manifest(source) -> dict:
    if isinstance(source, (str, Path)):
        raw = json.loads(Path(source).read_text(encoding="utf-8"))
    else:
        raw = dict(source)
    if not isinstance(raw, dict):
        raise ValueError("manifest must be a JSON object")
    required = {"intent", "processes", "initial_artifacts", "paths"}
    missing = required - set(raw)
    if missing:
        raise ValueError("manifest missing fields: " + ", ".join(sorted(missing)))
    if not isinstance(raw["processes"], list) or not raw["processes"]:
        raise ValueError("manifest processes must be a non-empty list")
    if not isinstance(raw["initial_artifacts"], dict):
        raise ValueError("initial_artifacts must be an object")
    if not isinstance(raw["paths"], dict):
        raise ValueError("paths must be an object")
    return raw


def run_pipeline(manifest, *, worker_overrides=None) -> dict:
    """Execute one complete run and publish a release only after independent QA PASS."""
    config = _load_manifest(manifest)
    intent = IntentSpec.from_mapping(config["intent"])
    paths = {key: Path(value).resolve() for key, value in config["paths"].items()}
    for key in ("binary_store", "runtime_state", "journal", "release_dir"):
        if key not in paths:
            raise ValueError(f"paths.{key} is required")
    store = BinaryArtifactStore(paths["binary_store"])
    workers = WorkerRegistry()
    providers = config.get("providers", {})
    if not isinstance(providers, dict):
        raise ValueError("providers must be an object")

    workers.register("media.image.generate", image_worker(
        store, providers.get("image_command")), version=providers.get("image_version", "z-ai-cli-v1"))
    if providers.get("tts_command"):
        workers.register("media.audio.synthesize",
                         tts_worker(store, providers["tts_command"]),
                         version=providers.get("tts_version", "configured-tts-v1"))
    if providers.get("video_command"):
        workers.register("media.video.render",
                         video_worker(store, providers["video_command"]),
                         version=providers.get("video_version", "configured-video-v1"))
    workers.register("media.qa.structural",
                     StructuralMediaQAWorker(
                         store, ffprobe=providers.get("ffprobe", "ffprobe"),
                         require_video=providers.get("require_video", True),
                         require_audio=providers.get("require_audio", False),
                         min_duration=float(providers.get("min_duration", 0.1)),
                     ),
                     version="ffprobe-structural-v1")
    for capability, registration in (worker_overrides or {}).items():
        worker, version = registration
        workers.register(capability, worker, version=version)

    catalog = ProcessCatalog()
    for raw in config["processes"]:
        if not isinstance(raw, dict):
            raise ValueError("each process must be an object")
        catalog.upsert(ProcessSpec(
            process_id=raw["process_id"],
            requires=tuple(raw.get("requires", ())),
            produces=tuple(raw["produces"]),
            capability=raw["capability"],
            cost=float(raw.get("cost", 1.0)),
            risk=float(raw.get("risk", 0.0)),
            resources=tuple(raw.get("resources", ())),
        ), reason="manifest load")

    planner = DAGPlanner(catalog)
    plan = planner.plan_intent(intent, workers.capabilities)
    if plan.get("status") != "READY":
        return {"status": "BLOCKED", "stage": "planning", "plan": plan}
    engine = ExecutionEngine(
        catalog, workers,
        ArtifactRegistry(paths["runtime_state"]),
        paths["journal"],
    )
    run = engine.execute(
        plan,
        initial_artifacts=config["initial_artifacts"],
        max_retries=int(config.get("max_retries", 1)),
        approval_evidence=set(config.get("approval_evidence", ())),
    )
    if run.get("status") != "ACCEPTED":
        return {"status": run.get("status", "FAILED"), "stage": "runtime",
                "plan": plan, "run": run}

    snapshot = run["artifacts"]
    records = {record["name"]: record for record in snapshot["artifacts"]}
    qa_name = config.get("qa_output", "media_qa")
    video_name = config.get("video_output", "video")
    if qa_name not in records or video_name not in records:
        return {"status": "FAILED", "stage": "release",
                "reason": f"missing required artifacts: {qa_name}, {video_name}",
                "run": run}
    qa = records[qa_name]["value"]
    video_descriptor = records[video_name]["value"]
    if not isinstance(qa, dict) or qa.get("status") != "PASS":
        return {"status": "REJECTED", "stage": "independent_qa",
                "qa": qa, "run": run}
    # A PASS is meaningful only when the QA report attests to this exact
    # immutable video artifact, not merely to some other valid media file.
    if qa.get("artifact_id") != video_descriptor.get("artifact_id"):
        return {
            "status": "REJECTED",
            "stage": "independent_qa",
            "reason": "QA artifact_id does not match the release video artifact",
            "qa_artifact_id": qa.get("artifact_id"),
            "video_artifact_id": video_descriptor.get("artifact_id"),
            "run": run,
        }
    video_path = store.resolve(video_descriptor)

    release_dir = paths["release_dir"]
    release_dir.mkdir(parents=True, exist_ok=True)
    suffix = video_path.suffix or ".mp4"
    final_video = release_dir / ("final" + suffix)
    fd, temp_name = tempfile.mkstemp(prefix=".genesis-release-", dir=str(release_dir))
    os.close(fd)
    temp_video = Path(temp_name)
    try:
        shutil.copyfile(video_path, temp_video)
        if _sha256_file(temp_video) != video_descriptor["sha256"]:
            raise IOError("release copy checksum mismatch")
        os.replace(temp_video, final_video)
    finally:
        if temp_video.exists():
            temp_video.unlink()

    release = {
        "schema": "GENESIS-FINAL-ARTIFACT-1",
        "status": "RELEASE_CANDIDATE",
        "intent_id": intent.intent_id,
        "objective": intent.objective,
        "intent_sha256": _canonical_sha(config["intent"]),
        "plan_sha256": _canonical_sha(plan),
        "run_id": run["run_id"],
        "video": {
            "path": final_video.name,
            "artifact_id": video_descriptor["artifact_id"],
            "sha256": _sha256_file(final_video),
            "size_bytes": final_video.stat().st_size,
            "media_type": video_descriptor.get("media_type"),
        },
        "independent_qa": qa,
        "task_statuses": {key: value["status"] for key, value in run["tasks"].items()},
        "human_approvals_required": list(intent.required_approvals),
        "human_approvals_supplied": sorted(set(config.get("approval_evidence", ()))),
    }
    release_path = release_dir / "release.json"
    temp_release = release_path.with_suffix(".json.tmp")
    temp_release.write_text(json.dumps(release, ensure_ascii=False, sort_keys=True,
                                       indent=2) + "\n", encoding="utf-8")
    os.replace(temp_release, release_path)
    return {"status": "RELEASE_CANDIDATE", "release": release,
            "release_path": str(release_path), "video_path": str(final_video),
            "plan": plan, "run": run}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="path to a GENESIS run manifest JSON")
    args = parser.parse_args()
    try:
        result = run_pipeline(args.manifest)
    except Exception as exc:
        print(json.dumps({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if result["status"] == "RELEASE_CANDIDATE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
