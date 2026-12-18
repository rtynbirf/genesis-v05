#!/usr/bin/env python3
"""Validate the provenance-labelled AAPS cycle registry reconstruction.

This validator deliberately does not promote reconstructed records to canonical
or turn reconstructed dependency contours into an executable production DAG.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ALLOWED_STATUS = {"ACCEPTED_LOCKED", "ACCEPTED", "REGISTERED_REPORTED", "PROPOSED", "UNKNOWN"}
ID_RE = re.compile(r"^[A-Z][0-9]{2}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def validate(registry: dict, repo_root: Path) -> list[str]:
    errors: list[str] = []
    if not isinstance(registry, dict):
        return ["registry root must be an object"]
    if registry.get("schema") != "aaps.master-cycle-registry-reconstruction":
        errors.append("schema identifier mismatch")
    if registry.get("schema_version") != "0.1.0":
        errors.append("unsupported schema_version")
    if registry.get("authority") != "non_canonical_reconstruction":
        errors.append("reconstruction must never claim canonical authority")
    if registry.get("canonical_registry_found") is not False:
        errors.append("canonical_registry_found must remain false until direct evidence exists")
    if registry.get("execution_authority") is not False:
        errors.append("reconstructed registry must not grant execution authority")

    source = registry.get("source") or {}
    if not isinstance(source, dict):
        errors.append("source must be an object")
        source = {}
    source_path = source.get("path")
    if source.get("evidence_class") != "HISTORICAL_RECONSTRUCTION":
        errors.append("source evidence_class must be HISTORICAL_RECONSTRUCTION")
    if not isinstance(source_path, str) or not source_path:
        errors.append("source.path is required")
    else:
        candidate = (repo_root / source_path).resolve()
        try:
            candidate.relative_to(repo_root.resolve())
        except ValueError:
            errors.append("source.path escapes repository root")
        else:
            if not candidate.is_file():
                errors.append(f"source file missing: {source_path}")
            else:
                actual = git_blob_sha(candidate.read_bytes())
                if source.get("blob_sha") != actual:
                    errors.append(f"source blob SHA mismatch: expected {source.get('blob_sha')}, actual {actual}")

    cycles = registry.get("cycles")
    if not isinstance(cycles, list) or not cycles:
        errors.append("cycles must be a non-empty array")
        cycles = []
    ids: set[str] = set()
    for i, cycle in enumerate(cycles):
        if not isinstance(cycle, dict):
            errors.append(f"cycles[{i}] must be an object")
            continue
        cid = cycle.get("id")
        if not isinstance(cid, str) or not ID_RE.fullmatch(cid):
            errors.append(f"cycles[{i}].id has invalid format")
        elif cid in ids:
            errors.append(f"duplicate cycle id: {cid}")
        else:
            ids.add(cid)
        if cycle.get("status") not in ALLOWED_STATUS:
            errors.append(f"{cid}: invalid status")
        if not isinstance(cycle.get("responsibility"), str) or not cycle["responsibility"].strip():
            errors.append(f"{cid}: responsibility is required")
        if cycle.get("implementation") != "UNKNOWN":
            errors.append(f"{cid}: implementation must remain UNKNOWN absent implementation evidence")
        if not isinstance(cycle.get("evidence"), str) or not cycle["evidence"].strip():
            errors.append(f"{cid}: evidence locator/description is required")

    contours = registry.get("dependency_contours")
    if not isinstance(contours, list):
        errors.append("dependency_contours must be an array")
        contours = []
    for i, edge in enumerate(contours):
        if not isinstance(edge, dict):
            errors.append(f"dependency_contours[{i}] must be an object")
            continue
        src, targets = edge.get("from"), edge.get("to")
        src_valid = isinstance(src, str) and src in ids
        if not src_valid:
            errors.append(f"dependency_contours[{i}]: unknown source cycle or invalid value {src!r}")
        if not isinstance(targets, list) or not targets:
            errors.append(f"dependency_contours[{i}]: to must be a non-empty array")
            targets = []
        if len(targets) != len(set(t for t in targets if isinstance(t, str))):
            errors.append(f"dependency_contours[{i}]: duplicate target cycle")
        for target in targets:
            target_valid = isinstance(target, str) and target in ids
            if not target_valid:
                errors.append(f"dependency_contours[{i}]: unknown target cycle or invalid value {target!r}")
            if src_valid and target_valid and target == src:
                errors.append(f"dependency_contours[{i}]: self-dependency {src}")
        if edge.get("evidence_class") != "HISTORICAL_RECONSTRUCTION":
            errors.append(f"dependency_contours[{i}]: unsupported evidence class")
        if edge.get("executable") is not False:
            errors.append(f"dependency_contours[{i}]: reconstructed edge must not be executable")

    # Contours are documentary relations, not an executable DAG. Still reject
    # duplicate source/target relations so provenance is not silently ambiguous.
    seen_relations: set[tuple[str, str, str]] = set()
    for i, edge in enumerate(contours):
        if not isinstance(edge, dict):
            continue
        src, targets, relation = edge.get("from"), edge.get("to"), edge.get("relation")
        if isinstance(src, str) and isinstance(targets, list) and isinstance(relation, str):
            for target in targets:
                if isinstance(target, str):
                    key = (src, target, relation)
                    if key in seen_relations:
                        errors.append(f"dependency_contours[{i}]: duplicate relation {key}")
                    seen_relations.add(key)

    if not registry.get("non_inferences"):
        errors.append("non_inferences must explicitly document limits")
    if not registry.get("reconciliation_requirements"):
        errors.append("reconciliation_requirements must not be empty")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        data = json.loads(args.registry.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(data, args.repo_root.resolve())
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"INVALID: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print(f"VALID: {len(data['cycles'])} cycles; {len(data['dependency_contours'])} reconstructed contours; canonical=false; execution=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
