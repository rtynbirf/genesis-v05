#!/usr/bin/env python3
"""Build a SHA-256 evidence manifest for one successful GENESIS engine CI run."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

INPUTS = [
    ".github/workflows/genesis-production-engine.yml",
    "GENESIS/engine/INTEGRATION_PROVENANCE.md",
    "GENESIS/engine/README.md",
    "GENESIS/engine/data/algorithms_1585.json",
    "GENESIS/engine/genesis_engine/__init__.py",
    "GENESIS/engine/genesis_engine/core.py",
    "GENESIS/engine/genesis_engine/gates.py",
    "GENESIS/engine/genesis_engine/events.py",
    "GENESIS/engine/genesis_engine/orchestrator.py",
    "GENESIS/engine/genesis_engine/planner.py",
    "GENESIS/engine/genesis_engine/cli.py",
    "GENESIS/engine/genesis_engine/andon.py",
    "GENESIS/engine/genesis_engine/kaizen.py",
    "GENESIS/engine/genesis_engine/metrics.py",
    "GENESIS/engine/genesis_engine/pokayoke.py",
    "GENESIS/engine/genesis_engine/product_gate_bridge.py",
    "GENESIS/engine/tests/test_engine.py",
    "GENESIS/engine/tests/test_engine_v2.py",
    "GENESIS/engine/tests/test_product_gate_bridge.py",
    "GENESIS/engine/tests/test_product_gate_bridge_integration.py",
    "GENESIS/engine/tests/test_evidence_manifest.py",
    "GENESIS/engine/scripts/__init__.py",
    "GENESIS/engine/scripts/build_evidence_manifest.py",
    "GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json",
    "GENESIS/production/apo-chemu/AGENT_WORK_RULES.json",
    "GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md",
    "GENESIS/production/full-cycle-1585/FULL_ROADMAP_1585.md",
    "GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md",
    "GENESIS/production/full-cycle-1585/ALGORITHM_CONTRACT_1585.md",
    "GENESIS/production/full-cycle-1585/full_cycle_registry_1585.json",
    "GENESIS/production/full-cycle-1585/OPERATING_BOARD_v1.4.md",
    "GENESIS/production/full-cycle-1585/VERTICAL_SLICE_ROADMAP_v1.md",
    "GENESIS/production/full-cycle-1585/QUALITY_OVER_QUANTITY_PROTOCOL_v1.md",
]
OUTPUTS = [
    "GENESIS/engine/out/state.json",
    "GENESIS/engine/out/next_briefs.md",
    "GENESIS/engine/out/manifest.json",
    "GENESIS/engine/out/ledger.jsonl",
]


def file_record(path: Path) -> dict:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return {"sha256": digest.hexdigest(), "bytes": size}


def build_manifest(repo_root: Path, metadata: dict) -> dict:
    repo_root = Path(repo_root)
    inputs, outputs = {}, {}
    for rel in INPUTS:
        path = repo_root / rel
        if not path.is_file():
            raise FileNotFoundError(f"required evidence input missing: {rel}")
        inputs[rel] = file_record(path)
    for rel in OUTPUTS:
        path = repo_root / rel
        if not path.is_file():
            raise FileNotFoundError(f"required runtime output missing: {rel}")
        outputs[rel] = file_record(path)
    return {
        "schema": "genesis-ci-evidence-manifest",
        "version": "1.0.0",
        "execution": {
            "commit_sha": metadata.get("commit_sha") or "UNAVAILABLE",
            "run_id": metadata.get("run_id") or "UNAVAILABLE",
            "actor": metadata.get("actor") or "UNAVAILABLE",
            "workflow": metadata.get("workflow") or "UNAVAILABLE",
            "branch": metadata.get("branch") or "UNAVAILABLE",
            "event": metadata.get("event") or "UNAVAILABLE",
            "run_attempt": metadata.get("run_attempt") or "UNAVAILABLE",
            "pr_number": metadata.get("pr_number") or "UNAVAILABLE",
            "test_result": metadata.get("test_result", "UNVERIFIED"),
            "test_command": [
                "python -m pytest tests/ -q",
                "python -m genesis_engine.cli verify",
                "python -m genesis_engine.cli bridge",
            ],
        },
        "inputs": inputs,
        "outputs": outputs,
    }


def main() -> int:
    engine_root = Path(__file__).resolve().parents[1]
    repo_root = engine_root.parent.parent
    manifest = build_manifest(repo_root, {
        "commit_sha": os.environ.get("GENESIS_COMMIT_SHA") or os.environ.get("GITHUB_SHA"),
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "actor": os.environ.get("GITHUB_ACTOR"),
        "workflow": os.environ.get("GITHUB_WORKFLOW"),
        "branch": os.environ.get("GITHUB_HEAD_REF") or os.environ.get("GITHUB_REF"),
        "event": os.environ.get("GITHUB_EVENT_NAME"),
        "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "pr_number": os.environ.get("GENESIS_PR_NUMBER"),
        "test_result": os.environ.get("GENESIS_TEST_RESULT", "UNVERIFIED"),
    })
    output = engine_root / "out" / "evidence_manifest.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"EVIDENCE MANIFEST: {output.relative_to(repo_root)}")
    print(f"SHA256 INPUTS: {len(manifest['inputs'])} · OUTPUTS: {len(manifest['outputs'])}")
    print(f"TEST RESULT: {manifest['execution']['test_result']} · COMMIT: {manifest['execution']['commit_sha']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
