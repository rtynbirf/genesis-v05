"""Read-only audit of GENESIS pipeline evidence references against a checkout."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

GATES = tuple(f"G{i}" for i in range(8))


def audit(manifest_path: Path, repository_root: Path) -> tuple[list[str], list[str]]:
    manifest_path = manifest_path.resolve()
    root = repository_root.resolve()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if data.get("schema") != "genesis-production-pipeline":
        raise ValueError("unsupported GENESIS pipeline schema")
    products = data.get("products")
    if not isinstance(products, dict) or not products:
        raise ValueError("manifest products must be a non-empty object")

    checked: list[str] = []
    missing: list[str] = []
    base = manifest_path.parent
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
                target = (base / ref).resolve()
                if not target.is_relative_to(root):
                    raise ValueError(f"{product_id}/{gate_id}: evidence escapes repository: {ref}")
                rel = target.relative_to(root).as_posix()
                checked.append(f"{product_id}/{gate_id}:{rel}")
                if not target.is_file() or target.stat().st_size == 0:
                    missing.append(f"{product_id}/{gate_id}:{rel}")
    return checked, missing


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        checked, missing = audit(args.manifest, args.repository_root)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Evidence references checked: {len(checked)}")
    print(f"Missing/empty evidence files: {len(missing)}")
    for item in missing:
        print(f"MISSING {item}")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
