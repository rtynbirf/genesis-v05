"""Execute the P0 Semantic Core Device goal through GENESIS META-ENGINE.

This is an additive production layer. Frozen engine_v0_2.py and witness_v05.py
remain untouched; existing MetaOperator/Ψ/W are reused for capability composition
and independent verification.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from genesis_meta_engine import (  # noqa: E402
    Goal, Operation, ProcessGenerator, accept, execute_plan, sha256,
    validate_plan, verify_evidence,
)
from engine_v0_2 import Budget, GenesisCompiler, Rule  # noqa: E402
from meta_operator import MetaOperator, capability_registry, detect_emergent  # noqa: E402
from witness_v05 import WitnessV05  # noqa: E402
from package_verified_source import build_artifact, verify_artifact  # noqa: E402
from two_process_e2e import run_parent  # noqa: E402


def _operation_registry() -> tuple[Operation, ...]:
    return (
        Operation(
            "00-capture-environment", "1.0.0", {},
            {
                "source_root": "text", "logs_root": "text", "output_root": "text",
                "source_commit": "text", "genesis_commit": "text",
                "workflow_run_id": "text", "python_version": "text",
                "cryptography_version": "text", "timeout": "number",
            },
            ("environment.capture",),
        ),
        Operation(
            "10-two-process-runtime", "1.0.0",
            {"source_root": "text", "source_commit": "text", "output_root": "text", "logs_root": "text", "timeout": "number"},
            {"process_trace": "object", "process_trace_file": "text", "process_log_file": "text"},
            ("two_process.runtime",),
        ),
        Operation(
            "20-package-source", "1.0.0",
            {
                "source_root": "text", "logs_root": "text", "output_root": "text",
                "process_trace": "object", "process_trace_file": "text", "process_log_file": "text",
                "source_commit": "text", "genesis_commit": "text",
                "workflow_run_id": "text", "python_version": "text",
                "cryptography_version": "text",
            },
            {"evidence_manifest": "object", "source_archive": "text", "evidence_file": "text"},
            ("artifact.package",),
        ),
        Operation(
            "30-verify-bundle", "1.0.0",
            {
                "source_root": "text", "logs_root": "text", "output_root": "text",
                "process_trace": "object", "evidence_manifest": "object",
                "source_archive": "text", "evidence_file": "text", "process_log_file": "text",
            },
            {"verification_report": "object"},
            ("evidence.verify",),
        ),
    )


def _compose_capabilities(operations: tuple[Operation, ...]) -> dict[str, Any]:
    """Record actual typed operation contracts through existing M/Ψ/W under Budget(24)."""
    budget = Budget(max_rules=24)
    compiler = GenesisCompiler(budget=budget)
    initial = {
        "identity": "PID1",
        "origin": ["genesis-p0-semantic-device"],
        "history": [],
        "data": {},
        "capabilities": [],
    }
    compiler.load_state(initial, "P0 typed production capability inventory")
    category_results = []
    for operation in operations:
        contract = {
            "operation_id": operation.operation_id,
            "version": operation.version,
            "inputs": dict(operation.inputs),
            "outputs": dict(operation.outputs),
            "provides_capabilities": list(operation.provides_capabilities),
            "contract_sha256": sha256(asdict(operation)),
        }
        rules = (
            Rule("set", f"operation:{operation.operation_id}", contract),
            *(Rule("append_capability", "capabilities", cap) for cap in operation.provides_capabilities),
        )
        accepted, verdict = compiler.propose(
            tuple(rules), [initial], reason=f"p0-operation-capability:{operation.operation_id}"
        )
        category_results.append({
            "operation_id": operation.operation_id,
            "accepted": accepted,
            "verdict": verdict,
            "rules": len(rules),
        })
        if not accepted:
            raise RuntimeError(f"MetaOperator rejected operation capability {operation.operation_id}: {verdict}")
        compiler.apply({"source": f"genesis-p0:{operation.operation_id}"})

    before = len(compiler.versions)
    evidence_rules = {
        "meta-mark": (
            Rule("set", "operation_ids", [op.operation_id for op in operations]),
            Rule("set", "p0_goal", "semantic-core-device-two-process-evidence"),
        )
    }
    tail_rules = (
        Rule("derive", "operation_count", "operation_ids"),
        Rule("append_capability", "capabilities", "genesis-p0-composed"),
    )
    priority = {"meta-mark": 5.0, "v1": 4.0, "v2": 4.0, "v3": 4.0, "v4": 4.0}
    delta_o = MetaOperator(compiler).compose_panorama(
        list(range(len(compiler.versions))), evidence_rules, tail_rules, [initial], priority
    )
    if not delta_o["accepted"]:
        raise RuntimeError(f"MetaOperator panorama rejected: {delta_o['verdict']}")
    compiler.apply({"source": "genesis-p0:capability-panorama"})

    child_rules = compiler.versions[-1].rules
    parents = [compiler.versions[i].rules for i in range(len(compiler.versions) - 1)]
    delta_c = detect_emergent(child_rules, parents, [initial])
    claim = {
        "emergent_keys": ["operation_count"],
        "born_from_version": compiler.operator.version,
    }
    delta_o_with_versions = {
        **delta_o,
        "versions_before": before,
        "versions_after": len(compiler.versions),
    }
    witness = WitnessV05("witness-v05/genesis-p0")
    witness_result = witness.witness_round(
        compiler, delta_o_with_versions, delta_c, [initial], claim
    )
    typed_capabilities = capability_registry(compiler, {}, [initial])
    active_capabilities = list(compiler.state["capabilities"])
    required = {
        "two_process.runtime", "artifact.package", "evidence.verify",
    }
    if not required.issubset(set(active_capabilities)):
        raise RuntimeError("MetaOperator capability composition omitted required production capability")
    if not delta_c.get("emergent") or "operation_count" not in delta_c.get("emergent_keys", []):
        raise RuntimeError("Ψ did not confirm emergent operation_count capability")
    if witness_result.get("overall") != "CONFIRMED" or not compiler.verify_ledger():
        raise RuntimeError("independent Witness did not confirm MetaOperator ledger and novelty")

    return {
        "budget": budget.__dict__,
        "category_results": category_results,
        "delta_O": delta_o_with_versions,
        "delta_C": delta_c,
        "active_capabilities": active_capabilities,
        "typed_capability_registry": typed_capabilities,
        "witness": witness_result,
        "ledger_valid": compiler.verify_ledger(),
        "versions": len(compiler.versions),
        "events": len(compiler.events),
        "operation_count": compiler.state["data"].get("operation_count"),
    }


def _manifest_implementation(inputs: Mapping[str, Any]) -> Mapping[str, Any]:
    source_root = Path(inputs["source_root"])
    logs_root = Path(inputs["logs_root"])
    output_root = Path(inputs["output_root"])
    trace_path = Path(inputs["process_trace_file"])
    process_log_path = Path(inputs["process_log_file"])
    if not process_log_path.is_file() or process_log_path.stat().st_size == 0:
        raise RuntimeError("two-process log missing before package operation")
    trace_on_disk = json.loads(trace_path.read_text(encoding="utf-8"))
    if trace_on_disk != inputs["process_trace"]:
        raise RuntimeError("process trace object differs from persisted trace")
    manifest = build_artifact(
        source_root, logs_root, output_root, trace_path,
        source_commit=inputs["source_commit"],
        genesis_commit=inputs["genesis_commit"],
        workflow_run_id=inputs["workflow_run_id"],
        python_version=inputs["python_version"],
        cryptography_version=inputs["cryptography_version"],
    )
    return {
        "evidence_manifest": manifest,
        "source_archive": str(output_root / "semantic-core-device-source.tar.gz"),
        "evidence_file": str(output_root / "evidence.json"),
    }


def _verify_implementation(inputs: Mapping[str, Any]) -> Mapping[str, Any]:
    source_root = Path(inputs["source_root"])
    logs_root = Path(inputs["logs_root"])
    output_root = Path(inputs["output_root"])
    trace_path = output_root / "two-process-e2e-trace.json"
    process_log_path = Path(inputs["process_log_file"])
    evidence_path = Path(inputs["evidence_file"])
    archive_path = Path(inputs["source_archive"])
    if not process_log_path.is_file() or process_log_path.stat().st_size == 0:
        raise RuntimeError("two-process log missing during independent verification")
    verify_artifact(source_root, logs_root, output_root)
    manifest = json.loads(evidence_path.read_text(encoding="utf-8"))
    trace = json.loads(trace_path.read_text(encoding="utf-8"))
    if manifest != inputs["evidence_manifest"] or trace != inputs["process_trace"]:
        raise RuntimeError("persisted evidence differs from planned operation outputs")
    if not archive_path.is_file():
        raise RuntimeError("source archive missing after independent verification")
    return {
        "verification_report": {
            "verified": True,
            "source_commit": manifest["source"]["commit"],
            "genesis_commit": manifest["producer"]["commit"],
            "source_archive_sha256": manifest["artifact"]["sha256"],
            "process_trace_sha256": manifest["execution"]["process_trace"]["sha256"],
            "evidence_manifest_sha256": hashlib.sha256(evidence_path.read_bytes()).hexdigest(),
            "message_id": trace["message_id"],
            "two_process_verdict": trace["verdict"],
            "process_log_sha256": hashlib.sha256(process_log_path.read_bytes()).hexdigest(),
        }
    }


def run(args: argparse.Namespace) -> dict[str, Any]:
    source_root = Path(args.source_root).resolve()
    logs_root = Path(args.logs_root).resolve()
    output_root = Path(args.output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    operations = _operation_registry()
    goal = Goal(
        required_outputs={
            "process_trace": "object",
            "evidence_manifest": "object",
            "source_archive": "text",
            "verification_report": "object",
        },
        required_capabilities=("two_process.runtime", "artifact.package", "evidence.verify"),
    )

    # Capability registry and M/Ψ/W are run against the same executable operation contracts.
    meta_evidence = _compose_capabilities(operations)
    active = set(meta_evidence["active_capabilities"])
    for operation in operations:
        if not set(operation.provides_capabilities).issubset(active):
            raise RuntimeError(f"operation not present in composed capability registry: {operation.operation_id}")

    plan = ProcessGenerator(operations).generate(goal)
    validate_plan(plan, operations)
    if plan.missing_outputs or plan.missing_capabilities:
        raise RuntimeError(f"generated plan is incomplete: {plan.missing_outputs}, {plan.missing_capabilities}")

    implementations = {
        "00-capture-environment": lambda _inputs: {
            "source_root": str(source_root),
            "logs_root": str(logs_root),
            "output_root": str(output_root),
            "source_commit": args.source_commit,
            "genesis_commit": args.genesis_commit,
            "workflow_run_id": args.workflow_run_id,
            "python_version": args.python_version,
            "cryptography_version": args.cryptography_version,
            "timeout": float(args.timeout),
        },
        "10-two-process-runtime": lambda inputs: _run_two_process(inputs),
        "20-package-source": _manifest_implementation,
        "30-verify-bundle": _verify_implementation,
    }

    result = execute_plan(plan, operations, implementations)
    evidence_verified = verify_evidence(plan, result, operations)
    acceptance = accept(plan, result, operations)
    if result.status != "COMPLETED" or not evidence_verified or acceptance != "PASS":
        raise RuntimeError(f"GENESIS goal acceptance failed: status={result.status}, evidence={evidence_verified}, verdict={acceptance}, blocked={result.blocked}")

    trace = result.outputs["process_trace"]
    manifest = result.outputs["evidence_manifest"]
    verification = result.outputs["verification_report"]
    trace_sha = manifest["execution"]["process_trace"]["sha256"]
    archive_sha = manifest["artifact"]["sha256"]
    evidence_path = output_root / "evidence.json"
    run_record = {
        "schema": "GENESIS-P0-GOAL-RUN-0.1",
        "producer": {"repository": "rtynbirf/genesis-v05", "commit": args.genesis_commit},
        "source": {"repository": "rtynbirf/singulyar", "commit": args.source_commit},
        "workflow_run_id": args.workflow_run_id,
        "goal": asdict(goal),
        "operation_registry": [asdict(op) for op in operations],
        "meta_operator": meta_evidence,
        "plan": asdict(plan),
        "execution": {
            "status": result.status,
            "evidence_verified": evidence_verified,
            "evidence": list(result.evidence),
            "blocked": list(result.blocked),
            "output_summary": {
                "process_trace": {"verdict": trace["verdict"], "message_id": trace["message_id"]},
                "evidence_manifest_sha256": hashlib.sha256(evidence_path.read_bytes()).hexdigest(),
                "source_archive": Path(result.outputs["source_archive"]).name,
                "verification_report": verification,
            },
        },
        "acceptance": acceptance,
        "evidence": {
            "process_trace_sha256": trace_sha,
            "source_archive_sha256": archive_sha,
            "evidence_manifest_sha256": hashlib.sha256(evidence_path.read_bytes()).hexdigest(),
        },
        "authority": {
            "production_enabled": False,
            "release_authorized": False,
            "human_signoff": "NOT_GRANTED",
            "independent_validation": "NOT_RUN",
        },
        "limitations": [
            "two OS processes run on one CI host; not two physical devices",
            "peer keys exchanged through temporary test files; not production PKI",
            "HTTP loopback transport; TLS/authentication not claimed",
            "no human UNDERSTOOD sign-off is fabricated",
        ],
    }
    run_path = output_root / "genesis-run.json"
    run_bytes = (json.dumps(run_record, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    run_path.write_bytes(run_bytes)
    summary = {
        "acceptance": acceptance,
        "plan_sha256": plan.plan_sha256,
        "planned_steps": [step.operation_id for step in plan.steps],
        "meta_operator_witness": meta_evidence["witness"]["overall"],
        "emergent_capability": "operation_count",
        "source_commit": args.source_commit,
        "genesis_commit": args.genesis_commit,
        "process_trace_sha256": trace_sha,
        "source_archive_sha256": archive_sha,
        "genesis_run_sha256": hashlib.sha256(run_bytes).hexdigest(),
        "message_id": trace["message_id"],
        "understood_confirmed": trace["receiver"]["understood_confirmed"],
    }
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return summary


def _run_two_process(inputs: Mapping[str, Any]) -> Mapping[str, Any]:
    output_root = Path(inputs["output_root"])
    trace_path = output_root / "two-process-e2e-trace.json"
    log_path = Path(inputs["logs_root"]) / "two-process-e2e.log"
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
        trace = run_parent(
            Path(inputs["source_root"]), trace_path, inputs["source_commit"],
            float(inputs["timeout"]),
        )
    log_text = captured.getvalue()
    if not log_text.strip():
        raise RuntimeError("two-process runtime produced an empty log")
    log_path.write_text(log_text, encoding="utf-8")
    print(log_text, end="")
    return {
        "process_trace": trace,
        "process_trace_file": str(trace_path),
        "process_log_file": str(log_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--logs-root", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--genesis-commit", required=True)
    parser.add_argument("--workflow-run-id", required=True)
    parser.add_argument("--python-version", required=True)
    parser.add_argument("--cryptography-version", required=True)
    parser.add_argument("--timeout", type=float, default=20.0)
    args = parser.parse_args()
    try:
        run(args)
    except Exception as exc:
        print(f"GENESIS P0 goal failed closed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
