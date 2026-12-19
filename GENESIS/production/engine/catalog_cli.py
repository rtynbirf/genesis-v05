"""Command-line entry point for importing the authoritative GENESIS production catalog."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from GENESIS.production.engine.registry_loader import build_production_queue


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=root / "GENESIS/production/full-cycle-1585/full_cycle_registry_1585.json")
    parser.add_argument("--source", type=Path, default=root / "GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md")
    parser.add_argument("--output", type=Path, help="write the complete machine-readable queue snapshot")
    args = parser.parse_args(argv)

    try:
        queue = build_production_queue(
            args.registry.read_text(encoding="utf-8"),
            args.source.read_text(encoding="utf-8"),
        )
    except (OSError, ValueError) as exc:
        print(f"GENESIS catalog import failed: {exc}", file=sys.stderr)
        return 2

    snapshot = queue.snapshot()
    rendered = json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(json.dumps({
        "total": snapshot["total"],
        "counts": snapshot["counts"],
        "event_log_valid": snapshot["event_log_valid"],
        "scheduled_items": sum(1 for row in snapshot["items"] if row["status"] != "NOT_STARTED"),
        "output": str(args.output) if args.output else None,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
