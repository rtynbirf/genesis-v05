#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 — manifest-driven Intent -> Artifact media runner.

The manifest defines a revisable process graph. Providers are explicit argv
arrays (never shell strings); outputs are immutable binary artifacts. The
existing v0.6 planner/runtime own dependency resolution, parallelism, cache,
provenance and bounded recovery.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from media_adapters_v07 import (
    BinaryArtifactStore,
    CommandMediaWorker,
    StructuralMediaQAWorker,
)
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry


SCHEMA = "GENESIS-MEDIA-PIPELINE-1"


def _read_json(path: str | Path) -> dict:
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read JSON manifest {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("manifest root must be an object")
    return value


def build(manifest: dict, root: str | Path):
    if manifest.get("schema") != SCHEMA:
        raise ValueError(f"manifest schema must be {SCHEMA}")
    intent = IntentSpec.from_mapping(manifest.get("intent"))
    providers = manifest.get("providers", {})
    processes = manifest.get("processes", [])
    if not isinstance(providers, dict) or not isinstance(processes, list) or not processes:
        raise ValueError("providers must be an object and processes a non-empty list")

    root = Path(root).resolve()
    store = BinaryArtifactStore(root / "binary")
    catalog = ProcessCatalog()
    workers = WorkerRegistry()
    seen = set()

    for item in processes:
        if not isinstance(item, dict):
            raise ValueError("each process must be an object")
        required = {"process_id", "requires", "produces", "provider"}
        if not required.issubset(item):
            raise ValueError(f"process missing fields: {sorted(required - set(item))}")
        pid = item["process_id"]
        capability = item["provider"]
        if not isinstance(pid, str) or not pid.strip() or pid in seen:
            raise ValueError(f"invalid or duplicate process_id: {pid!r}")
        seen.add(pid)
        if not isinstance(capability, str) or capability not in providers:
            raise ValueError(f"process {pid} references unknown provider {capability!r}")
        spec = providers[capability]
        if not isinstance(spec, dict):
            raise ValueError(f"provider {capability} must be an object")
        kind = spec.get("kind")
        version = spec.get("version", "1")
        if not isinstance(version, str) or not version.strip():
            raise ValueError(f"provider {capability} version is required")

        if kind == "ffprobe":
            worker = StructuralMediaQAWorker(
                store,
                ffprobe=spec.get("executable", "ffprobe"),
                require_video=bool(spec.get("require_video", True)),
                require_audio=bool(spec.get("require_audio", False)),
                min_duration=float(spec.get("min_duration", 0.1)),
            )
        elif kind in {"image", "audio", "video", "binary"}:
            command = spec.get("command")
            if not isinstance(command, list) or not command or not all(
                isinstance(arg, str) and arg for arg in command
            ):
                raise ValueError(f"provider {capability} needs a non-empty command argv list")
            if not any("{output}" in arg for arg in command):
                raise ValueError(f"provider {capability} command must include {{output}}")
            output_name = spec.get("output_name", item["produces"][0])
            if len(item["produces"]) != 1 or output_name != item["produces"][0]:
                raise ValueError(f"binary provider {capability} must produce exactly output_name")
            worker = CommandMediaWorker(
                command, store, output_name=output_name,
                artifact_type=spec.get("artifact_type", kind),
                producer=f"{capability}@{version}",
                timeout_seconds=int(spec.get("timeout_seconds", 900)),
            )
        else:
            raise ValueError(f"unsupported provider kind for {capability}: {kind!r}")

        workers.register(capability, worker, version=version)
        catalog.upsert(
            ProcessSpec(
                process_id=pid,
                requires=tuple(item["requires"]),
                produces=tuple(item["produces"]),
                capability=capability,
                cost=float(item.get("cost", 1)),
                risk=float(item.get("risk", 0)),
                resources=tuple(item.get("resources", ())),
            ),
            reason=f"manifest:{intent.intent_id}",
        )

    return intent, catalog, workers, store


def run_manifest(manifest: dict, root: str | Path, *, retries: int = 1,
                 replans: int = 1, approvals: set[str] | None = None) -> dict:
    intent, catalog, workers, _store = build(manifest, root)
    goal = GoalSpec(intent.intent_id, intent.required_outputs)
    planner = DAGPlanner(catalog)
    plan = planner.plan(
        goal,
        available_capabilities=workers.capabilities,
        initial_artifacts=intent.initial_artifacts,
        max_cost=intent.max_cost,
        max_parallel=intent.max_parallel,
        excluded_processes=intent.excluded_processes,
    )
    registry = ArtifactRegistry(Path(root) / "registry")
    engine = ExecutionEngine(catalog, workers, registry, Path(root) / "events.jsonl")
    initial = manifest.get("initial_artifacts", {})
    if not isinstance(initial, dict):
        raise ValueError("initial_artifacts must be an object")
    result = engine.execute_with_recovery(
        planner, goal, max_replans=replans, max_retries=retries,
        max_cost=intent.max_cost, max_parallel=intent.max_parallel,
        initial_artifacts=initial, approval_evidence=approvals or set(),
    )
    result["plan"] = plan
    result["intent_id"] = intent.intent_id
    result["required_outputs"] = list(intent.required_outputs)
    result["acceptance_criteria"] = intent.acceptance_criteria or {}
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="path to GENESIS-MEDIA-PIPELINE-1 JSON")
    parser.add_argument("--workdir", default=".genesis-run")
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--replans", type=int, default=1)
    parser.add_argument("--approval", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        manifest = _read_json(args.manifest)
        result = run_manifest(
            manifest, args.workdir, retries=args.retries,
            replans=args.replans, approvals=set(args.approval),
        )
        output = Path(args.workdir) / "run-result.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, default=str) + "\n",
            encoding="utf-8",
        )
        print(json.dumps({
            "status": result.get("status"),
            "intent_id": result.get("intent_id"),
            "result_file": str(output),
        }, ensure_ascii=False))
        return 0 if result.get("status") == "ACCEPTED" else 2
    except Exception as exc:
        print(f"GENESIS pipeline error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
