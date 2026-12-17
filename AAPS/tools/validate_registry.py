#!/usr/bin/env python3
"""Validate the provenance-labelled AAPS Master Cycle Registry reconstruction.

This tool validates a partial evidence snapshot. It deliberately does not promote
reconstructed entries into an authoritative registry or infer UNKNOWN fields.
Only Python's standard library is required.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ALLOWED_CONFIDENCE = {
    "RECONSTRUCTED",
    "REPORTED_ACCEPTED",
    "REPORTED_REGISTRATION",
    "PROPOSED",
}
ALLOWED_STATUS = {
    "UNKNOWN",
    "ACCEPTED",
    "ACCEPTED / LOCKED",
    "REGISTERED (reported)",
    "PROPOSED NEXT",
}
REQUIRED_CYCLE_FIELDS = {
    "id", "name", "version", "status", "priority", "mode",
    "responsibility", "evidence", "confidence",
}


class RegistryValidationError(ValueError):
    """Raised when a reconstruction snapshot violates its data contract."""


def validate_registry(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["root must be a JSON object"]

    if data.get("schema_version") != "0.1.0":
        errors.append("schema_version must be '0.1.0'")
    if data.get("kind") != "provenance-labelled-reconstruction":
        errors.append("kind must identify a provenance-labelled reconstruction")
    if data.get("canonical") is not False:
        errors.append("canonical must be false; this file is not the original registry")
    if data.get("status") != "PARTIAL":
        errors.append("status must remain PARTIAL until source reconciliation")

    source = data.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object")
    else:
        for field in ("repository", "path", "blob_sha"):
            if not isinstance(source.get(field), str) or not source[field].strip():
                errors.append(f"source.{field} must be a non-empty string")

    cycles = data.get("cycles")
    if not isinstance(cycles, list) or not cycles:
        errors.append("cycles must be a non-empty array")
        return errors

    seen: set[str] = set()
    for index, cycle in enumerate(cycles):
        prefix = f"cycles[{index}]"
        if not isinstance(cycle, dict):
            errors.append(f"{prefix} must be an object")
            continue

        missing = REQUIRED_CYCLE_FIELDS - cycle.keys()
        if missing:
            errors.append(f"{prefix} missing fields: {', '.join(sorted(missing))}")
            continue

        cycle_id = cycle["id"]
        if not isinstance(cycle_id, str) or not cycle_id.strip():
            errors.append(f"{prefix}.id must be a non-empty string")
        elif cycle_id in seen:
            errors.append(f"duplicate cycle id: {cycle_id}")
        else:
            seen.add(cycle_id)

        for field in ("name", "version", "status", "priority", "mode",
                      "responsibility", "evidence", "confidence"):
            value = cycle[field]
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field} must be a non-empty string; use UNKNOWN explicitly")

        if isinstance(cycle["status"], str) and cycle["status"] not in ALLOWED_STATUS:
            errors.append(f"{prefix}.status is not in the controlled vocabulary")
        if isinstance(cycle["confidence"], str) and cycle["confidence"] not in ALLOWED_CONFIDENCE:
            errors.append(f"{prefix}.confidence is not in the controlled vocabulary")

        # A proposal must never be represented as accepted/registered.
        if cycle["confidence"] == "PROPOSED" and cycle["status"] != "PROPOSED NEXT":
            errors.append(f"{prefix}: PROPOSED evidence cannot claim accepted/registered status")
        if cycle["confidence"] == "REPORTED_REGISTRATION" and cycle["status"] != "REGISTERED (reported)":
            errors.append(f"{prefix}: registration evidence must remain explicitly reported")
        if cycle["status"] == "UNKNOWN" and cycle["confidence"] != "RECONSTRUCTED":
            errors.append(f"{prefix}: UNKNOWN status must remain reconstruction-labelled")
        if isinstance(cycle["status"], str) and cycle["status"] in {"ACCEPTED", "ACCEPTED / LOCKED"} and cycle["confidence"] != "REPORTED_ACCEPTED":
            errors.append(f"{prefix}: accepted status requires reported-acceptance evidence")
        if cycle["status"] == "PROPOSED NEXT" and cycle["confidence"] != "PROPOSED":
            errors.append(f"{prefix}: proposed status requires PROPOSED evidence")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "registry",
        nargs="?",
        default=str(Path(__file__).resolve().parents[1] / "registry" / "reconstruction.snapshot.json"),
        help="path to a provenance-labelled registry JSON snapshot",
    )
    args = parser.parse_args(argv)
    path = Path(args.registry)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"ERROR: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}", file=sys.stderr)
        return 2

    errors = validate_registry(data)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        print(f"INVALID: {len(errors)} issue(s)")
        return 1

    print(f"VALID: {len(data['cycles'])} reconstructed entries; canonical=false; status=PARTIAL")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
