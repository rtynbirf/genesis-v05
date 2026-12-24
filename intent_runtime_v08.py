#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.11 — one-call Intent -> verified artifact execution with adaptive recovery.

Integration boundary over the existing v0.6 planner/runtime. It does not invent
media providers: callers register real workers explicitly.

Recovery semantics (additive, GENESIS v0.11): when a task fails, the failed
process implementation is EXCLUDED and the intent is recompiled into a new plan
through plan_intent — recovery replaces the implementation, it does not blind-retry
the same call. Acceptance criteria (including the independent QA verdict gate)
re-apply on every revision. The loop is bounded by max_replans; when no viable
alternative implementation remains, the run stays FAILED/BLOCKED — nothing is
promoted on the strength of absence.

Independent checks (additive, GENESIS v0.11): the caller may attach witness
checkers that re-read the FINAL artifact evidence after the run is accepted.
A check verdict that is not PASS (including an exception or an unreadable
verdict) REJECTS the envelope — the creator of a result is never the only
judge of its quality.

A run is successful only when the runtime accepts a complete revision and every
requested output has a content-addressed artifact record in the registry.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Sequence

from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry

SCHEMA = "GENESIS-INTENT-RUN-0.11"


def _check_name(check: Callable[[dict], dict], index: int) -> str:
    name = getattr(check, "check_name", None)
    if name:
        return str(name)
    return getattr(check, "__name__", type(check).__name__)


def execute_intent(
    intent: IntentSpec | dict,
    catalog: ProcessCatalog,
    workers: WorkerRegistry,
    *,
    artifacts: ArtifactRegistry | None = None,
    journal_path: str | Path | None = None,
    initial_artifacts: dict[str, Any] | None = None,
    approval_evidence: set[str] | None = None,
    max_retries: int = 1,
    max_replans: int = 1,
    independent_checks: Sequence[Callable[[dict], dict]] | None = None,
) -> dict:
    """Compile and execute an intent; return a reproducible evidence envelope.

    BLOCKED plans and missing approvals are returned as explicit outcomes.
    A failed revision excludes its failed process implementations and replans
    while intent-level contracts (acceptance criteria, approvals) are preserved.
    No output is promoted as final unless the runtime accepts the complete plan
    and every intent.required_outputs entry resolves in the artifact store.
    """
    spec = IntentSpec.from_mapping(intent) if isinstance(intent, dict) else intent
    spec.validate()
    if max_replans < 0:
        raise ValueError("max_replans must be non-negative")
    registry = artifacts or ArtifactRegistry()
    planner = DAGPlanner(catalog)
    engine = ExecutionEngine(catalog, workers, registry, journal_path)

    excluded = set(spec.excluded_processes)
    attempts: list[dict] = []
    run: dict | None = None
    last_plan: dict | None = None
    revision = 0
    replan_blockers: list[dict] = []
    while True:
        revision_spec = spec
        if excluded != set(spec.excluded_processes):
            revision_spec = replace(
                spec, excluded_processes=tuple(sorted(excluded))
            )
        plan = planner.plan_intent(revision_spec, workers.capabilities)
        last_plan = plan
        if plan.get("status") != "READY":
            attempts.append({
                "revision": revision,
                "excluded_processes": sorted(excluded),
                "plan_status": plan.get("status"),
                "run_status": None,
            })
            replan_blockers.append({
                "kind": "replan_blocked",
                "revision": revision,
                "reason": plan.get("reason"),
                "capability_gaps": plan.get("capability_gaps", []),
            })
            break
        run = engine.execute(
            plan,
            initial_artifacts=initial_artifacts,
            max_retries=max_retries,
            approval_evidence=approval_evidence,
        )
        attempts.append({
            "revision": revision,
            "excluded_processes": sorted(excluded),
            "plan_status": plan.get("status"),
            "run_status": run.get("status"),
        })
        if run.get("status") == "ACCEPTED":
            break
        failed = {
            pid for pid, task in run.get("tasks", {}).items()
            if task.get("status") == "FAILED"
        }
        if not failed or revision >= max_replans:
            break
        excluded |= failed
        revision += 1

    if run is None:
        # No revision ever reached execution: every plan was BLOCKED.
        return {
            "schema": SCHEMA,
            "status": "BLOCKED",
            "intent_id": spec.intent_id,
            "plan": last_plan,
            "run": None,
            "final_artifacts": {},
            "blockers": replan_blockers
            or (last_plan or {}).get("capability_gaps", []),
            "recovery": _recovery_summary(attempts, excluded, max_replans),
            "evidence": {
                "catalog_version": (last_plan or {}).get("catalog_version"),
                "runtime_schema": None,
                "run_id": None,
                "artifact_count": registry.snapshot()["artifact_count"],
                "requested_outputs": list(spec.required_outputs),
            },
        }

    snapshot = registry.snapshot()
    by_id = {item["artifact_id"]: item for item in snapshot["artifacts"]}
    final_artifacts = {}
    missing = []
    for name in spec.required_outputs:
        artifact_id = snapshot["latest"].get(name)
        if artifact_id is None or artifact_id not in by_id:
            missing.append(name)
        else:
            final_artifacts[name] = by_id[artifact_id]

    accepted = run.get("status") == "ACCEPTED" and not missing
    status = "ACCEPTED" if accepted else run.get("status", "UNKNOWN")
    blockers = []
    check_failures: list[dict] = []
    if accepted and independent_checks:
        evidence = {
            "run_id": run.get("run_id"),
            "intent_id": spec.intent_id,
            "final_artifacts": final_artifacts,
        }
        for index, check in enumerate(independent_checks):
            try:
                verdict = check(dict(evidence))
            except Exception as exc:  # noqa: BLE001 — a broken witness is a failed witness
                check_failures.append({
                    "check": _check_name(check, index),
                    "error": f"{type(exc).__name__}: {exc}",
                })
                continue
            if not isinstance(verdict, dict) or verdict.get("status") != "PASS":
                check_failures.append({
                    "check": _check_name(check, index),
                    "verdict": verdict,
                })
        if check_failures:
            accepted = False
            status = "REJECTED"
            blockers.append({
                "kind": "independent_check_failed",
                "failures": check_failures,
            })
    if missing:
        blockers.append({"kind": "missing_final_artifacts", "outputs": missing})
    if run.get("missing_approvals"):
        blockers.append({
            "kind": "missing_approvals",
            "approvals": run["missing_approvals"],
        })
    if run.get("reason"):
        blockers.append({"kind": "runtime", "reason": run["reason"]})
    if not accepted:
        blockers.extend(replan_blockers)

    return {
        "schema": SCHEMA,
        "status": status,
        "intent_id": spec.intent_id,
        "objective": spec.objective,
        "plan": last_plan,
        "run": run,
        "final_artifacts": final_artifacts if accepted else {},
        "blockers": blockers,
        "recovery": _recovery_summary(attempts, excluded, max_replans),
        "evidence": {
            "catalog_version": last_plan.get("catalog_version"),
            "runtime_schema": run.get("schema"),
            "run_id": run.get("run_id"),
            "artifact_count": snapshot["artifact_count"],
            "requested_outputs": list(spec.required_outputs),
        },
    }


def _recovery_summary(attempts: list[dict], excluded: set[str], max_replans: int) -> dict:
    """Recovery history: which implementations were replaced and why it stopped."""
    return {
        "max_replans": max_replans,
        "revisions": len(attempts),
        "excluded_processes": sorted(excluded),
        "attempts": attempts,
    }
