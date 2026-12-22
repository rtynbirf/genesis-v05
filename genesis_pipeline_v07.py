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
from time import time

from media_adapters_v07 import (
    BinaryArtifactStore, CommandMediaWorker, StructuralMediaQAWorker,
    image_worker, tts_worker, video_worker,
)
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry
from judge_v01 import verify_release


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


def _journal_evidence(path: Path) -> dict:
    """Machine-checkable evidence that the run journal backs this manifest."""
    if not path.is_file():
        return {"events": 0, "sha256": _canonical_sha([])}
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {"events": len(lines), "sha256": _canonical_sha(lines)}


def _manifest_digest(deterministic: dict, verdict: str, stage: str) -> str:
    """Content hash over everything that must reproduce run-to-run."""
    return _canonical_sha({
        "schema": RUN_MANIFEST_SCHEMA,
        "verdict": verdict,
        "stage": stage,
        "deterministic": deterministic,
    })


def _write_run_manifest(release_dir: Path, manifest: dict) -> Path:
    release_dir.mkdir(parents=True, exist_ok=True)
    target = release_dir / "run_manifest.json"
    temp = target.with_suffix(".json.tmp")
    temp.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                               indent=2) + "\n", encoding="utf-8")
    os.replace(temp, target)
    return target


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


RUN_MANIFEST_SCHEMA = "GENESIS-RUN-MANIFEST-1"


def _deterministic_core(config: dict, intent, plan: dict, workers,
                        run: dict | None, *, independent_qa=None,
                        video_descriptor=None) -> dict:
    """Everything that must be identical when the same run is repeated.

    Volatile fields (timestamps, run ids, absolute paths, error text) are
    excluded here and kept in the provenance block instead.
    """
    tasks = (run or {}).get("tasks", {})
    qa_core = None
    if isinstance(independent_qa, dict):
        qa_core = {key: value for key, value in independent_qa.items()
                   if key != "path"}
    video_core = None
    if isinstance(video_descriptor, dict):
        video_core = {
            "artifact_id": video_descriptor.get("artifact_id"),
            "sha256": video_descriptor.get("sha256"),
            "artifact_type": video_descriptor.get("artifact_type"),
            "media_type": video_descriptor.get("media_type"),
            "size_bytes": video_descriptor.get("size_bytes"),
        }
    return {
        "intent": config["intent"],
        "intent_sha256": _canonical_sha(config["intent"]),
        "processes": config["processes"],
        "processes_sha256": _canonical_sha(config["processes"]),
        "acceptance_criteria": config["intent"].get("acceptance_criteria", {}),
        "max_retries": int(config.get("max_retries", 1)),
        "plan": {
            "status": plan.get("status"),
            "goal_id": plan.get("goal_id"),
            "nodes": [
                {"process_id": node.get("process_id"),
                 "capability": node.get("capability"),
                 "requires": sorted(node.get("requires", ())),
                 "produces": sorted(node.get("produces", ())),
                 "depends_on": sorted(node.get("depends_on", ()))}
                for node in sorted(plan.get("nodes", []),
                                   key=lambda n: n.get("process_id", ""))
            ],
            "batches": [sorted(batch) for batch in plan.get("batches", [])],
        },
        "plan_sha256": _canonical_sha(plan),
        "worker_versions": dict(sorted(workers.versions.items())),
        "providers": config.get("providers", {}),
        "initial_artifacts_sha256": {
            name: _canonical_sha(value)
            for name, value in config["initial_artifacts"].items()
        },
        "required_approvals": list(intent.required_approvals),
        "approval_evidence": sorted(set(config.get("approval_evidence", ()))),
        "task_results": {
            pid: {
                "status": task.get("status"),
                "attempts": task.get("attempts"),
                "fingerprint": task.get("fingerprint"),
                "cache_hit": task.get("cache_hit"),
            }
            for pid, task in sorted(tasks.items())
        },
        "artifact_graph": sorted(
            (
                {
                    "name": record.get("name"),
                    "artifact_id": record.get("artifact_id"),
                    "producer": record.get("producer"),
                    "task_id": record.get("task_id"),
                    "parent_artifacts": record.get("parent_artifacts", {}),
                }
                for record in (run or {}).get("artifacts", {}).get("artifacts", [])
            ),
            key=lambda item: (item.get("name") or "", item.get("artifact_id") or ""),
        ),
        "video": video_core,
        "independent_qa": qa_core,
    }


def _assemble_manifest(deterministic: dict, *, verdict: str, stage: str,
                       reason: str, run: dict | None = None,
                       journal_path=None, release=None) -> dict:
    """Full run manifest: deterministic core + run-scoped provenance."""
    manifest = {
        "schema": RUN_MANIFEST_SCHEMA,
        "verdict": verdict,
        "stage": stage,
        "reason": reason,
        "deterministic": deterministic,
        "manifest_sha256": _manifest_digest(deterministic, verdict, stage),
    }
    provenance = {
        "created_at": time(),
        "run_id": (run or {}).get("run_id"),
        "journal": _journal_evidence(Path(journal_path)) if journal_path else None,
        "release": release,
    }
    if run is not None:
        provenance["task_errors"] = {
            pid: task.get("errors", [])
            for pid, task in sorted(run.get("tasks", {}).items())
            if task.get("errors")
        }
        provenance["artifacts_full"] = run.get("artifacts", {})
    manifest["provenance"] = provenance
    return manifest


def run_pipeline(manifest, *, worker_overrides=None) -> dict:
    """Execute one complete run and publish a release only after independent QA PASS.

    Every terminal state writes a reproducible run manifest: identical inputs,
    process ontology, worker versions and acceptance rules must yield an equal
    manifest_sha256. The Final Artifact Gate binds the QA evidence to the exact
    master file that gets published."""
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
        store, providers.get("image_command")), version=providers.get("image_version", "z-ai-cli-v2"))
    if providers.get("tts_command"):
        workers.register("media.audio.synthesize",
                         tts_worker(store, providers["tts_command"]),
                         version=providers.get("tts_version", "configured-tts-v2"))
    if providers.get("video_command"):
        workers.register("media.video.render",
                         video_worker(store, providers["video_command"]),
                         version=providers.get("video_version", "configured-video-v2"))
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
        deterministic = _deterministic_core(config, intent, plan, workers, None)
        manifest = _assemble_manifest(
            deterministic, verdict="BLOCKED", stage="planning",
            reason=plan.get("reason", "plan is not READY"),
        )
        manifest_path = _write_run_manifest(paths["release_dir"], manifest)
        return {"status": "BLOCKED", "stage": "planning", "plan": plan,
                "run_manifest_path": str(manifest_path)}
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
        deterministic = _deterministic_core(config, intent, plan, workers, run)
        manifest = _assemble_manifest(
            deterministic, verdict=str(run.get("status", "FAILED")), stage="runtime",
            reason="runtime did not accept every task",
        )
        manifest_path = _write_run_manifest(paths["release_dir"], manifest)
        return {"status": manifest["verdict"], "stage": "runtime",
                "plan": plan, "run": run, "run_manifest_path": str(manifest_path)}

    snapshot = run["artifacts"]
    records = {record["name"]: record for record in snapshot["artifacts"]}
    qa_name = config.get("qa_output", "media_qa")
    video_name = config.get("video_output", "video")
    if qa_name not in records or video_name not in records:
        deterministic = _deterministic_core(config, intent, plan, workers, run)
        manifest = _assemble_manifest(
            deterministic, verdict="FAILED", stage="release",
            reason=f"missing required artifacts: {qa_name}, {video_name}",
        )
        manifest_path = _write_run_manifest(paths["release_dir"], manifest)
        return {"status": "FAILED", "stage": "release",
                "reason": f"missing required artifacts: {qa_name}, {video_name}",
                "run": run, "run_manifest_path": str(manifest_path)}
    qa = records[qa_name]["value"]
    video_descriptor = records[video_name]["value"]
    if not isinstance(qa, dict) or qa.get("status") != "PASS":
        deterministic = _deterministic_core(config, intent, plan, workers, run,
                                            independent_qa=qa,
                                            video_descriptor=video_descriptor)
        manifest = _assemble_manifest(
            deterministic, verdict="REJECTED", stage="independent_qa",
            reason="independent QA verdict is not PASS",
        )
        manifest_path = _write_run_manifest(paths["release_dir"], manifest)
        return {"status": "REJECTED", "stage": "independent_qa",
                "qa": qa, "run": run, "run_manifest_path": str(manifest_path)}
    if qa.get("artifact_id") != video_descriptor.get("artifact_id"):
        # Final Artifact Gate: QA must attest the exact master file to publish.
        deterministic = _deterministic_core(config, intent, plan, workers, run,
                                            independent_qa=qa,
                                            video_descriptor=video_descriptor)
        manifest = _assemble_manifest(
            deterministic, verdict="REJECTED", stage="independent_qa",
            reason="QA report attests a different artifact than the release master",
        )
        manifest_path = _write_run_manifest(paths["release_dir"], manifest)
        return {"status": "REJECTED", "stage": "independent_qa",
                "reason": "qa_report does not attest the release master",
                "qa": qa, "run": run, "run_manifest_path": str(manifest_path)}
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

    deterministic = _deterministic_core(config, intent, plan, workers, run,
                                        independent_qa=qa,
                                        video_descriptor=video_descriptor)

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
    manifest = _assemble_manifest(
        deterministic, verdict="RELEASE_CANDIDATE", stage="release_published",
        reason="independent QA PASS bound to the published master",
        run=run, journal_path=paths["journal"], release=release,
    )
    manifest_path = _write_run_manifest(release_dir, manifest)

    # The independent judge re-opens persisted bytes. It does not trust the
    # runtime verdict or the in-memory release objects used by this function.
    judge_report = verify_release(release_dir, journal_path=paths["journal"])
    judge_report_path = release_dir / "judge_report.json"
    judge_report_path.write_text(
        json.dumps(judge_report, ensure_ascii=False, sort_keys=True, indent=2) + "\\n",
        encoding="utf-8",
    )
    if judge_report["verdict"] != "PASS":
        # Fail closed: withdraw every public release pointer and the copied master.
        for published in (release_path, final_video):
            try:
                published.unlink()
            except FileNotFoundError:
                pass
        rejected = _assemble_manifest(
            deterministic, verdict="REJECTED", stage="independent_judge",
            reason="independent release verification failed: "
                   + ", ".join(judge_report["failed_checks"]),
            run=run, journal_path=paths["journal"],
        )
        manifest_path = _write_run_manifest(release_dir, rejected)
        return {
            "status": "REJECTED", "stage": "independent_judge",
            "judge_report": judge_report,
            "judge_report_path": str(judge_report_path),
            "run_manifest_path": str(manifest_path), "plan": plan, "run": run,
        }

    return {"status": "RELEASE_CANDIDATE", "release": release,
            "release_path": str(release_path), "video_path": str(final_video),
            "run_manifest_path": str(manifest_path),
            "judge_report": judge_report,
            "judge_report_path": str(judge_report_path),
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
