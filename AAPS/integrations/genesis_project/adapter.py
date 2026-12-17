"""Read-only adapter for the GENESIS × «А ПОЧЕМУ?» production pipeline.

The adapter consumes the existing project-owned manifest. It never writes to the
GENESIS project, changes gate states, signs off work, or starts production jobs.
The upstream pipeline is pinned by its Git blob SHA to prevent silent drift.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ADAPTER_VERSION = "0.1.0"
SOURCE_REPOSITORY = "rtynbirf/genesis-v05"
SOURCE_PATH = "GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json"
PINNED_SOURCE_BLOB_SHA = "6dde1ad9ed1020e8a4b739859092e610586bef7a"
GATE_IDS = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")
ALLOWED_GATE_STATES = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


class SourceVersionMismatch(RuntimeError):
    """The upstream pipeline differs from the version pinned by this adapter."""


def git_blob_sha(content: bytes) -> str:
    """Return Git's SHA-1 blob ID for exact file bytes."""
    header = b"blob " + str(len(content)).encode("ascii") + b"\0"
    return hashlib.sha1(header + content).hexdigest()


def _inspect_evidence(repo_root: Path, project_root: Path, raw_path: Any) -> dict[str, Any]:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return {"path": raw_path, "state": "INVALID"}
    candidate_path = Path(raw_path)
    if candidate_path.is_absolute():
        return {"path": raw_path, "state": "UNSAFE_PATH"}

    resolved = (project_root / candidate_path).resolve()
    root = repo_root.resolve()
    if not resolved.is_relative_to(root):
        return {"path": raw_path, "state": "UNSAFE_PATH"}
    if not resolved.is_file():
        return {"path": raw_path, "state": "MISSING"}

    try:
        payload = resolved.read_bytes()
    except OSError:
        return {"path": raw_path, "state": "UNAVAILABLE"}

    if not payload:
        return {"path": raw_path, "state": "EMPTY"}
    return {
        "path": raw_path,
        "state": "PRESENT",
        "size_bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def inspect_project(repo_root: str | Path, *, expected_blob_sha: str = PINNED_SOURCE_BLOB_SHA) -> dict[str, Any]:
    """Read the pinned pipeline and return a normalized, evidence-linked snapshot."""
    root = Path(repo_root).resolve()
    project_root = root / "GENESIS" / "production" / "apo-chemu"
    pipeline_path = root / SOURCE_PATH
    try:
        raw = pipeline_path.read_bytes()
    except OSError as exc:
        raise FileNotFoundError(f"Cannot read upstream pipeline: {pipeline_path}") from exc

    actual_blob_sha = git_blob_sha(raw)
    if actual_blob_sha != expected_blob_sha:
        raise SourceVersionMismatch(
            f"GENESIS pipeline drift: expected {expected_blob_sha}, got {actual_blob_sha}"
        )

    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid upstream pipeline JSON: {exc}") from exc

    if not isinstance(manifest, dict):
        raise ValueError("Upstream pipeline root must be a JSON object")
    if manifest.get("schema") != "genesis-production-pipeline":
        raise ValueError("Unexpected upstream pipeline schema")
    products = manifest.get("products")
    if not isinstance(products, dict):
        raise ValueError("Upstream pipeline products must be an object")

    normalized_products = []
    for product_id, product in sorted(products.items()):
        if not isinstance(product_id, str) or not isinstance(product, dict):
            raise ValueError(f"Invalid product record: {product_id!r}")
        raw_gates = product.get("gates", {})
        if not isinstance(raw_gates, dict):
            raise ValueError(f"Product {product_id!r} gates must be an object")

        gates = []
        counts = {state: 0 for state in (*sorted(ALLOWED_GATE_STATES), "UNKNOWN", "INVALID")}
        for gate_id in GATE_IDS:
            gate = raw_gates.get(gate_id)
            if gate is None:
                gates.append({
                    "id": gate_id,
                    "status": "UNKNOWN",
                    "signoff": None,
                    "signoff_state": "NOT_RECORDED",
                    "evidence": [],
                })
                counts["UNKNOWN"] += 1
                continue
            if not isinstance(gate, dict):
                gates.append({
                    "id": gate_id,
                    "status": "INVALID",
                    "raw_status": None,
                    "signoff": None,
                    "signoff_state": "INVALID",
                    "evidence": [{"path": None, "state": "INVALID"}],
                })
                counts["INVALID"] += 1
                continue

            raw_status = gate.get("status")
            status = raw_status if isinstance(raw_status, str) and raw_status in ALLOWED_GATE_STATES else "INVALID"
            counts[status] += 1

            raw_evidence = gate.get("evidence", [])
            if not isinstance(raw_evidence, list):
                evidence = [{"path": None, "state": "INVALID"}]
            else:
                evidence = [
                    _inspect_evidence(root, project_root, item)
                    for item in raw_evidence
                ]

            signoff = gate.get("signoff")
            gates.append({
                "id": gate_id,
                "status": status,
                "raw_status": raw_status,
                "date": gate.get("date"),
                "owner": gate.get("who"),
                "note": gate.get("note"),
                "signoff": signoff,
                "signoff_state": ("RECORDED" if isinstance(signoff, str) and signoff.strip() else "NOT_RECORDED" if signoff is None or signoff == "" else "INVALID"),
                "evidence": evidence,
            })

        normalized_products.append({
            "id": product_id,
            "title": product.get("title"),
            "gates": gates,
            "gate_counts": counts,
        })

    return {
        "adapter": "aaps.genesis-project-readonly",
        "adapter_version": ADAPTER_VERSION,
        "read_only": True,
        "source": {
            "repository": SOURCE_REPOSITORY,
            "path": SOURCE_PATH,
            "blob_sha": actual_blob_sha,
            "pipeline_version": manifest.get("version"),
            "updated": manifest.get("updated"),
        },
        "products": normalized_products,
        "limitations": [
            "This is a read-only projection of the pinned project manifest.",
            "A gate PASS is not human sign-off; signoff is exposed separately.",
            "The adapter does not infer overall release readiness.",
            "Evidence PRESENT means a non-empty local file exists; it does not judge its semantic quality.",
            "No GENESIS files, statuses, assets, or production jobs are modified.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        default=str(Path(__file__).resolve().parents[3]),
        help="local checkout root of rtynbirf/genesis-v05",
    )
    args = parser.parse_args(argv)
    try:
        snapshot = inspect_project(args.repo_root)
    except (FileNotFoundError, SourceVersionMismatch, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(snapshot, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
