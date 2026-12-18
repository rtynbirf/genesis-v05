#!/usr/bin/env python3
"""Fail-closed drift check for evidence-labelled GENESIS artifact maps."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
MAP_GLOB = "AAPS/architecture/genesis_ep*_cycle_artifact_reconciliation.v0.1.0.json"


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\\0" + data).hexdigest()


def inspect_map(map_path: Path, repo_root: Path) -> tuple[list[tuple[str, str]], list[str]]:
    results: list[tuple[str, str]] = []
    errors: list[str] = []
    try:
        data = json.loads(map_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return results, [f"{map_path}: unreadable JSON: {exc}"]
    if data.get("schema") != "aaps.genesis-cycle-artifact-reconciliation":
        errors.append(f"{map_path}: schema identifier mismatch")
    if data.get("authority", {}).get("execution_authority") is not False:
        errors.append(f"{map_path}: execution_authority must be false")
    records = data.get("records")
    if not isinstance(records, list) or not records:
        return results, errors + [f"{map_path}: records must be a non-empty array"]
    seen: set[str] = set()
    for i, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"{map_path}: records[{i}] must be an object")
            continue
        rel = record.get("path")
        expected = record.get("git_blob_sha", record.get("blob_sha"))
        if not isinstance(rel, str) or not rel:
            errors.append(f"{map_path}: records[{i}].path required")
            continue
        if rel in seen:
            errors.append(f"{map_path}: duplicate source path {rel}")
            continue
        seen.add(rel)
        if not isinstance(expected, str) or not SHA_RE.fullmatch(expected):
            errors.append(f"{map_path}: invalid Git blob SHA for {rel}")
            continue
        candidate = (repo_root / rel).resolve()
        try:
            candidate.relative_to(repo_root.resolve())
        except ValueError:
            errors.append(f"{map_path}: source path escapes repository: {rel}")
            continue
        if not candidate.is_file():
            results.append((rel, "MISSING"))
            errors.append(f"MISSING: {rel}")
            continue
        actual = git_blob_sha(candidate.read_bytes())
        if actual != expected:
            results.append((rel, "CHANGED"))
            errors.append(f"CHANGED: {rel} expected={expected} actual={actual}")
        else:
            results.append((rel, "UNCHANGED"))
    return results, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--maps", nargs="*", type=Path)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    maps = args.maps or sorted(root.glob(MAP_GLOB))
    if not maps:
        print("INVALID: no source reconciliation maps found", file=sys.stderr)
        return 2
    total = {"UNCHANGED": 0, "CHANGED": 0, "MISSING": 0}
    errors: list[str] = []
    for map_path in maps:
        if not map_path.is_absolute():
            map_path = root / map_path
        results, map_errors = inspect_map(map_path, root)
        errors.extend(map_errors)
        for _, status in results:
            total[status] += 1
    print("SOURCE FINGERPRINTS: " + ", ".join(f"{k}={v}" for k, v in total.items()))
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"DRIFT CHECK FAILED: {len(errors)} issue(s)", file=sys.stderr)
        return 1
    print("DRIFT CHECK PASSED: all mapped source artifacts match recorded Git blob SHAs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
