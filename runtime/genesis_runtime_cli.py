#!/usr/bin/env python3
"""Container entry point for the GENESIS causal event graph runtime."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from emergence_event_graph import EmergenceEventGraph, GenesisEvent\nfrom artifact_registry import ArtifactRegistry


def main():
    parser = argparse.ArgumentParser(description="GENESIS causal event graph runtime")
    parser.add_argument("--ledger", default="/var/lib/genesis/events.jsonl")\n    parser.add_argument("--artifact-ledger", default="/var/lib/genesis/artifacts.jsonl")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="validate ledger and print SHA-256 snapshot")
    sub.add_parser("snapshot", help="print deterministic snapshot manifest")
    append = sub.add_parser("append", help="append one event from a JSON file or stdin")
    append.add_argument("--input", default="-", help="JSON event file; default stdin")\n    register = sub.add_parser("register-artifact", help="register existing production artifact bytes")\n    register.add_argument("--id", required=True)\n    register.add_argument("--path", required=True)\n    register.add_argument("--kind", required=True)\n    register.add_argument("--event-id")\n    inspect = sub.add_parser("verify-artifact", help="re-hash registered artifact bytes")\n    inspect.add_argument("--id", required=True)\n    sub.add_parser("list-artifacts", help="list recorded artifact metadata")
    args = parser.parse_args()
    ledger = Path(args.ledger)
    try:
        if args.command == "register-artifact":\n            row = ArtifactRegistry(args.artifact_ledger).register(args.id, args.path, args.kind, args.event_id)\n            print(json.dumps({"registered": row}, ensure_ascii=False))\n        elif args.command == "verify-artifact":\n            result = ArtifactRegistry(args.artifact_ledger).verify(args.id)\n            print(json.dumps(result, ensure_ascii=False))\n            return 0 if result["valid"] else 2\n        elif args.command == "list-artifacts":\n            print(json.dumps(ArtifactRegistry(args.artifact_ledger).records(), ensure_ascii=False))\n        elif args.command == "append":
            raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
            data = json.loads(raw)
            for key in ("inputs", "outputs", "evidence", "causal_parents"):
                data[key] = tuple(data.get(key, ()))
            data.setdefault("occurred_at", datetime.now(timezone.utc).isoformat())
            graph = EmergenceEventGraph.from_jsonl(ledger) if ledger.exists() else EmergenceEventGraph()
            event = GenesisEvent(**data)
            graph.append_to_ledger(event, ledger)
            print(json.dumps({"appended": event.event_id, "snapshot": graph.snapshot_manifest()}, ensure_ascii=False))
        elif args.command == "verify":
            graph = EmergenceEventGraph.from_jsonl(ledger)
            print(json.dumps({"valid": True, **graph.snapshot_manifest()}, ensure_ascii=False))
        else:
            graph = EmergenceEventGraph.from_jsonl(ledger)
            print(json.dumps(graph.snapshot_manifest(), ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"valid": False, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
