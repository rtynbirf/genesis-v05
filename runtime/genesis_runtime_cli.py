#!/usr/bin/env python3
"""Container entry point for the GENESIS causal event graph runtime."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from emergence_event_graph import EmergenceEventGraph, GenesisEvent
from artifact_registry import ArtifactRegistry


def main():
    parser = argparse.ArgumentParser(description="GENESIS causal event graph runtime")
    parser.add_argument("--ledger", default="/var/lib/genesis/events.jsonl")
    parser.add_argument("--artifact-ledger", default="/var/lib/genesis/artifacts.jsonl")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="validate ledger and print SHA-256 snapshot")
    sub.add_parser("snapshot", help="print deterministic snapshot manifest")
    append = sub.add_parser("append", help="append one event from a JSON file or stdin")
    append.add_argument("--input", default="-", help="JSON event file; default stdin")
    register = sub.add_parser("register-artifact", help="register existing production artifact bytes")
    register.add_argument("--id", required=True)
    register.add_argument("--path", required=True)
    register.add_argument("--kind", required=True)
    register.add_argument("--event-id")
    inspect = sub.add_parser("verify-artifact", help="re-hash registered artifact bytes")
    inspect.add_argument("--id", required=True)
    sub.add_parser("list-artifacts", help="list recorded artifact metadata")
    args = parser.parse_args()
    ledger = Path(args.ledger)
    try:
        if args.command == "register-artifact":
            if args.event_id:
                if not ledger.is_file():
                    raise ValueError("cannot bind artifact: event ledger does not exist")
                event_graph = EmergenceEventGraph.from_jsonl(ledger)
                event_graph.get(args.event_id)
            row = ArtifactRegistry(args.artifact_ledger).register(\n                args.id, args.path, args.kind, args.event_id,\n                event_graph.digest() if args.event_id else None)
            print(json.dumps({"registered": row}, ensure_ascii=False))
        elif args.command == "verify-artifact":
            registry = ArtifactRegistry(args.artifact_ledger)
            result = registry.verify(args.id)
            records = [row for row in registry.records() if row["artifact_id"] == args.id]
            producing_event_id = records[-1].get("producing_event_id")
            if producing_event_id:
                if not ledger.is_file():
                    result["event_link_valid"] = False
                else:
                    event_graph = EmergenceEventGraph.from_jsonl(ledger)
                    result["event_link_valid"] = any(
                        event.event_id == producing_event_id for event in event_graph.events()
                    )
                result["valid"] = (result["valid"] and result["event_link_valid"]\n                                   and result.get("event_graph_sha256_valid", False))
                if not result["valid"]:
                    result["verification_state"] = "FAIL"
            print(json.dumps(result, ensure_ascii=False))
            return 0 if result["valid"] else 2
        elif args.command == "list-artifacts":
            print(json.dumps(ArtifactRegistry(args.artifact_ledger).records(), ensure_ascii=False))
        elif args.command == "append":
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
