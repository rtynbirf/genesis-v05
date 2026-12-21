#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Canonical, content-addressed Run Manifest for a GENESIS Runtime execution."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
from typing import Any


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def write_run_manifest(
    directory: str | Path,
    *,
    plan: dict,
    run: dict,
    worker_versions: dict[str, str],
    context: dict | None = None,
) -> dict:
    """Persist one immutable manifest tying intent, DAG, workers and evidence together."""
    context = dict(context or {})
    artifact_records = run.get("artifacts", {}).get("artifacts", [])
    qa_records = [
        item for item in artifact_records
        if "qa" in str(item.get("name", "")).lower()
        or "verify" in str(item.get("name", "")).lower()
    ]
    final_records = [
        item for item in artifact_records
        if item.get("name") in {"final_artifact", "master_video"}
    ]
    plan_bytes = canonical_json(plan).encode("utf-8")
    manifest = {
        "schema": "GENESIS-RUN-MANIFEST-1",
        "run_id": run.get("run_id"),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "intent": context.get("intent", plan.get("goal_id")),
        "intent_source": context.get("intent_source", "runtime-plan"),
        "ontology_snapshot": context.get("ontology_snapshot", plan.get("ontology_snapshot")),
        "dag": {
            "goal_id": plan.get("goal_id"),
            "nodes": plan.get("nodes", []),
            "batches": plan.get("batches", []),
            "plan_sha256": hashlib.sha256(plan_bytes).hexdigest(),
        },
        "source_revision": context.get("source_revision"),
        "worker_versions": dict(sorted(worker_versions.items())),
        "tasks": run.get("tasks", {}),
        "artifacts": artifact_records,
        "qa_evidence": qa_records,
        "final_artifacts": final_records,
        "verdict": run.get("status", "UNKNOWN"),
    }
    encoded = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    manifest_sha256 = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    target = root / f"{run.get('run_id', 'unknown-run')}.manifest.json"
    if target.exists():
        existing = target.read_text(encoding="utf-8")
        if existing != encoded:
            raise FileExistsError(f"immutable Run Manifest already exists with different content: {target}")
    else:
        fd, temp_name = tempfile.mkstemp(prefix=".run-manifest-", dir=str(root))
        os.close(fd)
        temp = Path(temp_name)
        try:
            temp.write_text(encoded, encoding="utf-8")
            os.replace(temp, target)
        finally:
            if temp.exists():
                temp.unlink()
    return {
        "path": str(target.resolve()),
        "sha256": manifest_sha256,
        "schema": manifest["schema"],
        "run_id": manifest["run_id"],
        "verdict": manifest["verdict"],
    }
