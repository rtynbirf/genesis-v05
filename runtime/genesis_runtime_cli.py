#!/usr/bin/env python3
"""Executable entry point for the GENESIS causal production runtime."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "GENESIS" / "architecture"))

from emergence_event_graph import EmergenceEventGraph, GenesisEvent
from artifact_registry import ArtifactRegistry
from dependency_planner import DependencyPlanner
from process_state_machine import ProcessStateMachine
from orchestrator import Orchestrator
from execution_handlers import handlers_for_plan


def graph_prefix_digest(graph, event_count):
    events = graph.events()
    if event_count < 1 or event_count > len(events):
        raise ValueError("causal snapshot event count is outside current history")
    prefix = EmergenceEventGraph()
    for event in events[:event_count]:
        prefix.append(event)
    return prefix.digest()


def main():
    parser = argparse.ArgumentParser(description="GENESIS causal production runtime")
    parser.add_argument("--ledger", default="/var/lib/genesis/events.jsonl")
    parser.add_argument("--artifact-ledger", default="/var/lib/genesis/artifacts.jsonl")
    parser.add_argument("--state-ledger", default="/var/lib/genesis/process-states.jsonl")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    sub.add_parser("snapshot")
    append = sub.add_parser("append")
    append.add_argument("--input", default="-")
    register = sub.add_parser("register-artifact")
    register.add_argument("--id", required=True)
    register.add_argument("--path", required=True)
    register.add_argument("--kind", required=True)
    register.add_argument("--event-id")
    inspect = sub.add_parser("verify-artifact")
    inspect.add_argument("--id", required=True)
    sub.add_parser("list-artifacts")
    plan = sub.add_parser("plan")
    plan.add_argument("--input", default="-")
    execute = sub.add_parser("execute")
    execute.add_argument("--input", required=True, help="JSON executable plan")
    execute.add_argument("--workspace", required=True)
    execute.add_argument("--report", required=True)
    execute.add_argument("--max-workers", type=int, default=4)
    transition = sub.add_parser("transition")
    transition.add_argument("--process-id", required=True)
    transition.add_argument("--to-state", required=True)
    transition.add_argument("--expected-version", required=True, type=int)
    transition.add_argument("--reason", required=True)
    transition.add_argument("--evidence", action="append", default=[])
    transition.add_argument("--verification-state", default="UNKNOWN")
    transition.add_argument("--idempotency-key", required=True)
    transition.add_argument("--actor", default="cli")
    inspect_state = sub.add_parser("process-state")
    inspect_state.add_argument("--process-id", required=True)
    args = parser.parse_args()
    ledger = Path(args.ledger)
    try:
        if args.command == "execute":
            plan_data = json.loads(Path(args.input).read_text(encoding="utf-8"))
            handlers = handlers_for_plan(plan_data, args.workspace)
            report = Orchestrator(handlers, max_workers=args.max_workers).execute(plan_data)
            report_path = Path(args.report)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
            print(json.dumps({"report": str(report_path), "execution_state": report["execution_state"],
                              "completed_operation_ids": report["completed_operation_ids"],
                              "acceptance_claim": "NONE"}, ensure_ascii=False))
            return 0 if report["execution_state"] == "COMPLETED" else 2
        elif args.command == "plan":
            raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
            data = json.loads(raw)
            result = DependencyPlanner(data["operations"]).plan(
                data.get("targets", []), data.get("available_capabilities", []),
                data.get("available_resources", []))
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "transition":
            row = ProcessStateMachine(args.state_ledger).transition(
                args.process_id, args.to_state, expected_version=args.expected_version,
                reason=args.reason, evidence=args.evidence,
                verification_state=args.verification_state,
                idempotency_key=args.idempotency_key, actor=args.actor)
            print(json.dumps({"transition": row}, ensure_ascii=False))
        elif args.command == "process-state":
            machine = ProcessStateMachine(args.state_ledger)
            print(json.dumps({"process_id": args.process_id,
                              "state": machine.current(args.process_id),
                              "version": machine.version(args.process_id),
                              "history": machine.history(args.process_id)}, ensure_ascii=False))
        elif args.command == "register-artifact":
            graph_sha = None
            event_count = None
            if args.event_id:
                if not ledger.is_file():
                    raise ValueError("cannot bind artifact: event ledger does not exist")
                graph = EmergenceEventGraph.from_jsonl(ledger)
                graph.get(args.event_id)
                event_count = len(graph.events())
                graph_sha = graph.digest()
            row = ArtifactRegistry(args.artifact_ledger).register(
                args.id, args.path, args.kind, args.event_id, graph_sha, event_count)
            print(json.dumps({"registered": row}, ensure_ascii=False))
        elif args.command == "verify-artifact":
            registry = ArtifactRegistry(args.artifact_ledger)
            result = registry.verify(args.id)
            record = [row for row in registry.records() if row["artifact_id"] == args.id][-1]
            event_id = record.get("producing_event_id")
            if event_id:
                graph = EmergenceEventGraph.from_jsonl(ledger) if ledger.is_file() else EmergenceEventGraph()
                try:
                    graph.get(event_id)
                    result["event_link_valid"] = True
                    result["event_graph_sha256_valid"] = (
                        graph_prefix_digest(graph, record["producing_event_count"])
                        == record["producing_graph_sha256"])
                except (KeyError, ValueError):
                    result["event_link_valid"] = False
                    result["event_graph_sha256_valid"] = False
                result["valid"] = (result["valid"] and result["event_link_valid"]
                                   and result["event_graph_sha256_valid"])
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
            print(json.dumps({"appended": event.event_id,
                              "snapshot": graph.snapshot_manifest()}, ensure_ascii=False))
        elif args.command == "verify":
            graph = EmergenceEventGraph.from_jsonl(ledger)
            print(json.dumps({"valid": True, **graph.snapshot_manifest()}, ensure_ascii=False))
        else:
            graph = EmergenceEventGraph.from_jsonl(ledger)
            print(json.dumps(graph.snapshot_manifest(), ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
