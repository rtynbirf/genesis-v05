#!/usr/bin/env python3
"""Validate the consolidated, non-canonical EP001-EP003 artifact coverage index."""
from __future__ import annotations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "AAPS/architecture/cycle_artifact_coverage.v0.1.0.json"
REGISTRY = ROOT / "AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(index: dict, registry: dict, sources: list[dict]) -> list[str]:
    errors = []
    if index.get("schema") != "aaps.cycle-artifact-coverage":
        errors.append("invalid coverage schema")
    authority = index.get("authority", {})
    if authority.get("execution_authority") is not False:
        errors.append("coverage index must not grant execution authority")
    if authority.get("registry") != "AAPS-MCR-REC-002_non_canonical":
        errors.append("coverage index must identify non-canonical registry")
    cycle_ids = {c.get("id") for c in registry.get("cycles", [])}
    observed: dict[str, int] = {}
    external: dict[str, int] = {}
    for source in sources:
        if source.get("audit_id") not in {"AAPS-MI-014", "AAPS-MI-015"}:
            errors.append("unexpected source audit")
        for record in source.get("records", []):
            candidates = record.get("cycle_candidates", [])
            for candidate in candidates:
                cid = candidate.get("cycle")
                if cid in cycle_ids:
                    observed[cid] = observed.get(cid, 0) + 1
                else:
                    external[cid] = external.get(cid, 0) + 1
            domain = record.get("candidate_domain")
            if domain:
                if domain in cycle_ids:
                    observed[domain] = observed.get(domain, 0) + 1
                else:
                    external[domain] = external.get(domain, 0) + 1
    for row in index.get("cycle_coverage", []):
        cid = row.get("cycle")
        if cid not in cycle_ids:
            errors.append(f"coverage references unknown reconstructed cycle: {cid}")
            continue
        actual = observed.get(cid, 0)
        if row.get("evidence_records") != actual:
            errors.append(f"{cid}: expected {actual} evidence records, got {row.get('evidence_records')}")
        if actual == 0 and row.get("coverage") not in {"NO_DIRECT_ARTIFACT_MAPPING", "UNKNOWN", "PROPOSED_ONLY"}:
            errors.append(f"{cid}: zero-evidence status is overstated")
        if actual > 0 and row.get("coverage") in {"NO_DIRECT_ARTIFACT_MAPPING", "UNKNOWN", "PROPOSED_ONLY"}:
            errors.append(f"{cid}: evidence exists but coverage says none/unknown")
    if len(index.get("inputs", [])) != 2:
        errors.append("exactly two source maps (MI-014 and MI-015) are required")
    if not index.get("safety_invariants"):
        errors.append("safety invariants are required")
    return errors


def main() -> int:
    try:
        index = load(INDEX)
        registry = load(REGISTRY)
        sources = [load(ROOT / item["path"]) for item in index["inputs"]]
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(index, registry, sources)
    if errors:
        print("\\n".join(f"ERROR: {e}" for e in errors), file=sys.stderr)
        return 1
    print(f"VALID: {len(index['cycle_coverage'])} cycle rows; evidence counts reconciled against MI-014/MI-015; canonical=false; execution=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
