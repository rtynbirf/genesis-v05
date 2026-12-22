#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.1 — independent, fail-closed verifier for a published release.

This module deliberately does not import the planner, runtime, pipeline, media
adapters, or their verification helpers. It re-reads the release package from
disk and recomputes its evidence using only the Python standard library.

The verifier detects inconsistent or modified package contents. Because the
current package is not signed, its hashes are integrity checks, not proof of
authorship or protection against an attacker who can rewrite every file and
recompute every digest.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


JUDGE_SCHEMA = "GENESIS-INDEPENDENT-JUDGE-1"
MANIFEST_SCHEMA = "GENESIS-RUN-MANIFEST-1"
RELEASE_SCHEMA = "GENESIS-FINAL-ARTIFACT-1"


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")


def _sha256_value(value: Any) -> str:
    return hashlib.sha256(_canonical_bytes(value)).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def _check(checks: dict, name: str, condition: bool, detail: str) -> None:
    checks[name] = {
        "verdict": "PASS" if condition else "FAIL",
        "detail": detail,
    }


def verify_release(release_dir: str | Path, *,
                   journal_path: str | Path | None = None) -> dict:
    """Independently verify release.json, run_manifest.json, master and journal.

    All checks are recomputed from persisted bytes. Missing, malformed,
    contradictory, or unresolvable evidence produces FAIL, never PASS.
    """
    root = Path(release_dir).resolve()
    checks: dict[str, dict] = {}
    errors: list[str] = []
    try:
        if not root.is_dir():
            raise ValueError("release directory does not exist")
        release_path = root / "release.json"
        manifest_path = root / "run_manifest.json"
        release = _read_json(release_path)
        manifest = _read_json(manifest_path)

        _check(checks, "release_schema",
               release.get("schema") == RELEASE_SCHEMA,
               "release schema identifier")
        _check(checks, "manifest_schema",
               manifest.get("schema") == MANIFEST_SCHEMA,
               "run manifest schema identifier")
        _check(checks, "release_verdict",
               release.get("status") == "RELEASE_CANDIDATE",
               "release status must be RELEASE_CANDIDATE")
        _check(checks, "manifest_verdict",
               manifest.get("verdict") == "RELEASE_CANDIDATE"
               and manifest.get("stage") == "release_published",
               "manifest must describe a published release candidate")

        deterministic = manifest.get("deterministic")
        provenance = manifest.get("provenance")
        if not isinstance(deterministic, dict) or not isinstance(provenance, dict):
            raise ValueError("manifest deterministic/provenance blocks are missing")

        expected_manifest_sha = _sha256_value({
            "schema": MANIFEST_SCHEMA,
            "verdict": manifest.get("verdict"),
            "stage": manifest.get("stage"),
            "deterministic": deterministic,
        })
        _check(checks, "manifest_digest",
               manifest.get("manifest_sha256") == expected_manifest_sha,
               "recomputed deterministic manifest digest")

        video = release.get("video")
        video_core = deterministic.get("video")
        qa = release.get("independent_qa")
        qa_core = deterministic.get("independent_qa")
        if not all(isinstance(item, dict) for item in (video, video_core, qa, qa_core)):
            raise ValueError("release video/QA evidence is missing or malformed")

        video_name = video.get("path")
        safe_name = (isinstance(video_name, str) and bool(video_name)
                     and Path(video_name).name == video_name
                     and video_name not in {".", ".."})
        _check(checks, "master_path",
               safe_name, "master path must be a basename inside release directory")
        if not safe_name:
            raise ValueError("unsafe or missing release master path")
        master_path = (root / video_name).resolve()
        if root not in master_path.parents or not master_path.is_file():
            raise ValueError("release master is missing or outside release directory")

        actual_sha = _sha256_file(master_path)
        actual_size = master_path.stat().st_size
        _check(checks, "master_sha256",
               actual_sha == video.get("sha256")
               == video_core.get("sha256")
               == video.get("artifact_id")
               == video_core.get("artifact_id"),
               "master bytes match release and deterministic artifact identifiers")
        _check(checks, "master_size",
               actual_size == video.get("size_bytes") == video_core.get("size_bytes"),
               "master byte size matches release and deterministic manifest")

        _check(checks, "qa_verdict",
               qa.get("status") == "PASS" and qa_core.get("status") == "PASS",
               "QA verdict is PASS in both persisted records")
        _check(checks, "qa_binding",
               qa.get("artifact_id") == video.get("artifact_id")
               and qa_core.get("artifact_id") == video_core.get("artifact_id")
               and qa == qa_core,
               "QA evidence is identical and bound to the exact master artifact")

        _check(checks, "intent_binding",
               release.get("intent_sha256") == deterministic.get("intent_sha256")
               and release.get("plan_sha256") == deterministic.get("plan_sha256"),
               "release intent and plan hashes match deterministic manifest")
        intent_record = deterministic.get("intent")
        _check(checks, "intent_identity",
               isinstance(intent_record, dict)
               and release.get("intent_id") == intent_record.get("intent_id")
               and release.get("objective") == intent_record.get("objective"),
               "release intent identity and objective match the source intent")
        artifact_graph = deterministic.get("artifact_graph")
        full_records = provenance.get("artifacts_full", {}).get("artifacts", [])
        master_records = [
            record for record in full_records
            if isinstance(record, dict)
            and isinstance(record.get("value"), dict)
            and record["value"].get("artifact_id") == video.get("artifact_id")
            and record["value"].get("sha256") == video.get("sha256")
        ] if isinstance(full_records, list) else []
        graph_ids = {
            item.get("artifact_id") for item in artifact_graph
            if isinstance(item, dict)
        } if isinstance(artifact_graph, list) else set()
        graph_binds_master = any(
            record.get("artifact_id") in graph_ids for record in master_records
        )
        _check(checks, "artifact_lineage",
               graph_binds_master,
               "runtime artifact graph and full provenance identify the published master")
        _check(checks, "human_approval_binding",
               release.get("human_approvals_required") == deterministic.get("required_approvals")
               and release.get("human_approvals_supplied") == deterministic.get("approval_evidence"),
               "release approval record matches the deterministic intent evidence")
        _check(checks, "run_binding",
               release.get("run_id") == provenance.get("run_id")
               and bool(release.get("run_id")),
               "release and manifest identify the same execution")
        _check(checks, "provenance_release",
               provenance.get("release") == release,
               "manifest provenance contains the exact release record")

        expected_tasks = {
            name: item.get("status")
            for name, item in deterministic.get("task_results", {}).items()
            if isinstance(item, dict)
        }
        published_tasks = release.get("task_statuses")
        _check(checks, "task_acceptance",
               isinstance(published_tasks, dict)
               and published_tasks == expected_tasks
               and bool(expected_tasks)
               and all(value in {"ACCEPTED", "REUSED"}
                       for value in expected_tasks.values()),
               "all runtime tasks accepted and release statuses match manifest")

        if journal_path is None:
            raise ValueError("journal_path is required for independent journal verification")
        journal = Path(journal_path).resolve()
        journal_evidence = provenance.get("journal")
        if not isinstance(journal_evidence, dict) or not journal.is_file():
            raise ValueError("journal file or manifest journal evidence is missing")
        lines = [line for line in journal.read_text(encoding="utf-8").splitlines()
                 if line.strip()]
        parsed = [json.loads(line) for line in lines]
        event_types = [event.get("event") for event in parsed if isinstance(event, dict)]
        run_id = release.get("run_id")
        same_run = bool(parsed) and all(
            isinstance(event, dict) and event.get("run_id") == run_id
            for event in parsed
        )
        _check(checks, "journal_digest",
               journal_evidence.get("events") == len(lines)
               and journal_evidence.get("sha256") == _sha256_value(lines),
               "journal line count and independently recomputed SHA-256")
        _check(checks, "journal_run",
               same_run and "RUN_STARTED" in event_types and "RUN_FINISHED" in event_types,
               "journal events belong to this run and contain start/finish")
        finish_events = [event for event in parsed
                         if isinstance(event, dict) and event.get("event") == "RUN_FINISHED"]
        _check(checks, "journal_terminal_status",
               bool(finish_events)
               and finish_events[-1].get("status") == "ACCEPTED",
               "last run-finished event records ACCEPTED")

    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
        checks.setdefault("package_readability", {
            "verdict": "FAIL", "detail": errors[-1],
        })

    failed = [name for name, item in checks.items() if item.get("verdict") != "PASS"]
    verdict = "PASS" if not errors and not failed else "FAIL"
    return {
        "schema": JUDGE_SCHEMA,
        "verdict": verdict,
        "checks": checks,
        "failed_checks": failed,
        "errors": errors,
        "scope": [
            "release and manifest consistency",
            "manifest digest",
            "master file bytes and size",
            "QA-to-master binding",
            "intent, plan and run identity",
            "runtime task acceptance",
            "journal digest and terminal event",
        ],
        "trust_limit": (
            "Unsigned hashes detect inconsistency/tampering but do not establish "
            "authorship or resist an attacker able to rewrite and rehash the package."
        ),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_dir")
    parser.add_argument("--journal", required=True)
    args = parser.parse_args()
    result = verify_release(args.release_dir, journal_path=args.journal)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    raise SystemExit(0 if result["verdict"] == "PASS" else 1)
