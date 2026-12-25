#!/usr/bin/env python3
"""Read-only, evidence-bound capability completion audit for GENESIS.

A capability is complete only when implementation, tests, integration and
exact-commit CI evidence are present and all declared dependencies are complete.
This tool cannot execute tasks, change production gates or authorize release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REGISTRY_DEFAULT = "CAPABILITY_REGISTRY_v01.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
STATE_SETS = {
    "implementation": {"PRESENT", "PARTIAL", "ABSENT", "UNKNOWN"},
    "tests": {"PRESENT", "PARTIAL", "ABSENT", "UNKNOWN"},
    "integration": {"INTEGRATED", "PARTIAL", "NOT_INTEGRATED", "UNKNOWN"},
    "verification": {"PASS", "FAIL", "NOT_RUN", "UNKNOWN"},
}


def git_blob_sha(data: bytes) -> str:
    """Return Git's SHA-1 blob object id for exact byte content."""
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()


def valid_relpath(value: Any) -> bool:
    if not isinstance(value, str) or not value or value.startswith(("/", "\\\\")):
        return False
    return all(part not in ("", ".", "..") for part in Path(value).parts)


def verify_refs(value: Any, label: str, root: Path, errors: list[str]) -> list[dict]:
    if not isinstance(value, list):
        errors.append(f"{label}: expected an array")
        return []
    verified = []
    for index, ref in enumerate(value):
        prefix = f"{label}[{index}]"
        if not isinstance(ref, dict):
            errors.append(f"{prefix}: expected an object")
            continue
        path, expected = ref.get("path"), ref.get("git_blob_sha")
        if not valid_relpath(path):
            errors.append(f"{prefix}: unsafe or invalid repository path")
            continue
        if not isinstance(expected, str) or not HEX40.fullmatch(expected):
            errors.append(f"{prefix}: git_blob_sha must be 40 lowercase hex characters")
            continue
        target = (root / path).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{prefix}: path escapes repository root")
            continue
        if not target.is_file():
            errors.append(f"{prefix}: evidence file does not exist: {path}")
            continue
        actual = git_blob_sha(target.read_bytes())
        if actual != expected:
            errors.append(f"{prefix}: stale evidence for {path}: expected {expected}, observed {actual}")
            continue
        verified.append(ref)
    return verified


def check_dependency_graph(by_id: dict[str, dict], errors: list[str]) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(cap_id: str) -> None:
        if cap_id in visiting:
            errors.append(f"dependency cycle detected at {cap_id}")
            return
        if cap_id in visited:
            return
        visiting.add(cap_id)
        dependencies = by_id[cap_id].get("depends_on", [])
        if not isinstance(dependencies, list):
            errors.append(f"{cap_id}: depends_on must be an array")
            dependencies = []
        for dependency in dependencies:
            if not isinstance(dependency, str) or dependency not in by_id:
                errors.append(f"{cap_id}: unknown dependency {dependency}")
                continue
            visit(dependency)
        visiting.remove(cap_id)
        visited.add(cap_id)

    for cap_id in by_id:
        visit(cap_id)


def validate_registry(document: Any, root: Path) -> tuple[list[str], dict]:
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["registry root must be an object"], {}

    if document.get("schema") != "genesis.capability-registry":
        errors.append("schema must be genesis.capability-registry")
    if document.get("version") != "0.1.0":
        errors.append("version must be 0.1.0")

    baseline = document.get("baseline")
    if not isinstance(baseline, dict):
        errors.append("baseline must be an object")
        baseline = {}
    commit = baseline.get("commit")
    if not isinstance(commit, str) or not HEX40.fullmatch(commit):
        errors.append("baseline.commit must be a 40-character lowercase commit SHA")

    capabilities = document.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities:
        errors.append("capabilities must be a non-empty array")
        capabilities = []

    by_id: dict[str, dict] = {}
    for index, cap in enumerate(capabilities):
        if not isinstance(cap, dict):
            errors.append(f"capabilities[{index}] must be an object")
            continue
        cap_id = cap.get("id")
        if not isinstance(cap_id, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", cap_id):
            errors.append(f"capabilities[{index}].id is invalid")
            continue
        if cap_id in by_id:
            errors.append(f"duplicate capability id: {cap_id}")
            continue
        by_id[cap_id] = cap

    check_dependency_graph(by_id, errors)
    items: dict[str, dict] = {}

    for cap_id, cap in by_id.items():
        blocks = {}
        for name, allowed in STATE_SETS.items():
            block = cap.get(name, {})
            if not isinstance(block, dict):
                errors.append(f"{cap_id}.{name} must be an object")
                block = {}
            if block.get("status") not in allowed:
                errors.append(f"{cap_id}.{name}.status is invalid")
            blocks[name] = block

        impl_refs = verify_refs(blocks["implementation"].get("evidence", []),
                                f"{cap_id}.implementation.evidence", root, errors)
        test_refs = verify_refs(blocks["tests"].get("evidence", []),
                                f"{cap_id}.tests.evidence", root, errors)
        integration_refs = verify_refs(blocks["integration"].get("evidence", []),
                                       f"{cap_id}.integration.evidence", root, errors)

        impl_status = blocks["implementation"].get("status")
        test_status = blocks["tests"].get("status")
        integration_status = blocks["integration"].get("status")
        verification = blocks["verification"]
        verification_status = verification.get("status")

        if impl_status in ("PRESENT", "PARTIAL") and not impl_refs:
            errors.append(f"{cap_id}: {impl_status} implementation requires verified source evidence")
        if impl_status == "ABSENT" and impl_refs:
            errors.append(f"{cap_id}: ABSENT implementation cannot carry source evidence")
        if test_status in ("PRESENT", "PARTIAL") and not test_refs:
            errors.append(f"{cap_id}: {test_status} tests require verified test evidence")
        if test_status == "ABSENT" and test_refs:
            errors.append(f"{cap_id}: ABSENT tests cannot carry test evidence")
        if integration_status in ("INTEGRATED", "PARTIAL") and not integration_refs:
            errors.append(f"{cap_id}: {integration_status} requires verified integration evidence")
        if integration_status == "NOT_INTEGRATED" and integration_refs:
            errors.append(f"{cap_id}: NOT_INTEGRATED cannot carry integration evidence")
        if impl_status == "ABSENT" and integration_status == "INTEGRATED":
            errors.append(f"{cap_id}: absent implementation cannot be integrated")

        if verification_status == "PASS":
            if verification.get("conclusion") != "success":
                errors.append(f"{cap_id}: PASS requires workflow conclusion=success")
            if verification.get("run_head_sha") != commit:
                errors.append(f"{cap_id}: PASS must be bound to baseline.commit")
            run_id = verification.get("run_id")
            if not isinstance(run_id, (str, int)) or not str(run_id).isdigit():
                errors.append(f"{cap_id}: PASS requires a numeric workflow run_id")
            if not isinstance(verification.get("workflow"), str) or not verification.get("workflow"):
                errors.append(f"{cap_id}: PASS requires a workflow name")
        elif any(verification.get(key) is not None
                 for key in ("run_id", "run_head_sha", "conclusion", "workflow")):
            errors.append(f"{cap_id}: non-PASS verification cannot carry success evidence")

        deps = cap.get("depends_on", [])
        if not isinstance(deps, list):
            deps = []
        items[cap_id] = {
            "id": cap_id,
            "name": cap.get("name", cap_id),
            "implementation": impl_status or "UNKNOWN",
            "tests": test_status or "UNKNOWN",
            "integration": integration_status or "UNKNOWN",
            "verification": verification_status or "UNKNOWN",
            "dependencies": deps,
            "evidence_counts": {
                "implementation": len(impl_refs),
                "tests": len(test_refs),
                "integration": len(integration_refs),
            },
            "note": cap.get("note", ""),
        }

    complete_cache: dict[str, bool] = {}

    def is_complete(cap_id: str, active: set[str] | None = None) -> bool:
        if cap_id in complete_cache:
            return complete_cache[cap_id]
        active = set() if active is None else active
        if cap_id in active or cap_id not in items:
            return False
        active.add(cap_id)
        item = items[cap_id]
        own = (
            item["implementation"] == "PRESENT"
            and item["tests"] == "PRESENT"
            and item["integration"] == "INTEGRATED"
            and item["verification"] == "PASS"
        )
        result = own and all(is_complete(dep, active.copy()) for dep in item["dependencies"])
        complete_cache[cap_id] = result
        return result

    for cap_id, item in items.items():
        item["complete"] = is_complete(cap_id)

    for item in items.values():
        blockers = []
        for field, expected in (
            ("implementation", "PRESENT"),
            ("tests", "PRESENT"),
            ("integration", "INTEGRATED"),
            ("verification", "PASS"),
        ):
            if item[field] != expected:
                blockers.append(f"{field}:{item[field]}")
        for dependency in item["dependencies"]:
            if dependency in items and not items[dependency]["complete"]:
                blockers.append(f"dependency:{dependency}")
        item["blockers"] = blockers

    report = {
        "schema": "genesis.capability-completion-report",
        "version": "0.1.0",
        "baseline_commit": commit,
        "baseline_ref": baseline.get("ref"),
        "capability_count": len(items),
        "complete_count": sum(1 for item in items.values() if item["complete"]),
        "incomplete_count": sum(1 for item in items.values() if not item["complete"]),
        "capabilities": list(items.values()),
    }
    return errors, report


def current_head(root: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository checkout root")
    parser.add_argument("--registry", default=REGISTRY_DEFAULT, help="registry path relative to root")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    registry_path = (root / args.registry).resolve()
    try:
        registry_path.relative_to(root)
    except ValueError:
        print("ERROR: registry path escapes repository root", file=sys.stderr)
        return 2
    try:
        document = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read capability registry: {exc}", file=sys.stderr)
        return 2

    errors, report = validate_registry(document, root)
    head = current_head(root)
    report["current_head"] = head
    report["baseline_matches_head"] = head == report.get("baseline_commit")
    report["validation"] = "FAIL" if errors else "PASS"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
