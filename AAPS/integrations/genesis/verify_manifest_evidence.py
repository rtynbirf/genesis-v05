"""Read-only, hash-producing audit of GENESIS pipeline evidence references."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

GATES = tuple(f"G{i}" for i in range(8))


def audit(manifest_path: Path, repository_root: Path) -> dict[str, Any]:
    manifest_path = manifest_path.resolve()
    root = repository_root.resolve()
    if not manifest_path.is_relative_to(root):
        raise ValueError("manifest must be inside repository root")
    raw_manifest = manifest_path.read_bytes()
    data = json.loads(raw_manifest)
    if not isinstance(data, dict):
        raise ValueError("manifest root must be an object")
    if data.get("schema") != "genesis-production-pipeline":
        raise ValueError("unsupported GENESIS pipeline schema")
    products = data.get("products")
    if not isinstance(products, dict) or not products:
        raise ValueError("manifest products must be a non-empty object")
    if any(not isinstance(key, str) or not key.strip() for key in products):
        raise ValueError("manifest product IDs must be non-empty strings")

    checked: list[dict[str, Any]] = []
    missing: list[str] = []
    for product_id, product in sorted(products.items()):
        gates = product.get("gates") if isinstance(product, dict) else None
        if not isinstance(gates, dict) or set(gates) != set(GATES):
            raise ValueError(f"{product_id}: expected exactly G0-G7")
        for gate_id in GATES:
            gate = gates[gate_id]
            if not isinstance(gate, dict):
                raise ValueError(f"{product_id}/{gate_id}: gate must be an object")
            refs = gate.get("evidence", [])
            if not isinstance(refs, list) or not all(isinstance(x, str) and x.strip() for x in refs):
                raise ValueError(f"{product_id}/{gate_id}: evidence must be non-empty path strings")
            for ref in refs:
                target = (manifest_path.parent / ref).resolve()
                if not target.is_relative_to(root):
                    raise ValueError(f"{product_id}/{gate_id}: evidence escapes repository: {ref}")
                rel = target.relative_to(root).as_posix()
                record = {
                    "product_id": product_id,
                    "gate_id": gate_id,
                    "reference": ref,
                    "repository_path": rel,
                    "exists": target.is_file() and target.stat().st_size > 0 if target.is_file() else False,
                }
                if record["exists"]:
                    payload = target.read_bytes()
                    record["size_bytes"] = len(payload)
                    record["sha256"] = hashlib.sha256(payload).hexdigest()
                else:
                    missing.append(f"{product_id}/{gate_id}:{rel}")
                checked.append(record)

    return {
        "schema": "aaps.genesis-evidence-audit",
        "schema_version": "0.2.0",
        "mode": "read_only",
        "source": {
            "manifest_path": manifest_path.relative_to(root).as_posix(),
            "manifest_sha256": hashlib.sha256(raw_manifest).hexdigest(),
            "product_count": len(products),
            "gate_count": len(products) * len(GATES),
        },
        "summary": {
            "references_checked": len(checked),
            "unique_files_present": len({x["repository_path"] for x in checked if x["exists"]}),
            "missing_or_empty": len(missing),
        },
        "references": checked,
        "missing": missing,
        "policy": {
            "source_gate_verdicts_unchanged": True,
            "human_signoff_not_inferred": True,
            "no_source_mutations": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, help="Write machine-readable JSON report")
    args = parser.parse_args()
    try:
        report = audit(args.manifest, args.repository_root)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    print(
        f"Evidence refs: {report['summary']['references_checked']}; "
        f"unique files: {report['summary']['unique_files_present']}; "
        f"missing/empty: {report['summary']['missing_or_empty']}",
        file=sys.stderr,
    )
    return 1 if report["missing"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
