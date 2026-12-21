#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 — intent-preserving recovery orchestration.

This module composes the existing v0.6 planner and runtime. It does not replace
either: every recovery revision is replanned from the original IntentSpec, so
acceptance criteria, approval requirements, budgets and preferences survive.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Any

from planner_v06 import DAGPlanner, IntentSpec
from runtime_v06 import ExecutionEngine


def execute_intent(
    planner: DAGPlanner,
    runtime: ExecutionEngine,
    intent: IntentSpec | dict[str, Any],
    *,
    max_replans: int = 1,
    max_retries: int = 1,
    initial_artifacts: dict[str, object] | None = None,
    approval_evidence: set[str] | None = None,
) -> dict:
    """Plan and execute an intent, selectively excluding failed implementations.

    The original intent contract is retained across every revision. Only failed
    process IDs are excluded; accepted artifacts remain in the runtime registry
    and can be reused by the next plan. Missing approvals and capability gaps
    stop the loop rather than being misclassified as recoverable failures.
    """
    if not isinstance(planner, DAGPlanner):
        raise TypeError("planner must be a DAGPlanner")
    if not isinstance(runtime, ExecutionEngine):
        raise TypeError("runtime must be an ExecutionEngine")
    if not isinstance(max_replans, int) or isinstance(max_replans, bool) or max_replans < 0:
        raise ValueError("max_replans must be a non-negative integer")
    if not isinstance(max_retries, int) or isinstance(max_retries, bool) or max_retries < 0:
        raise ValueError("max_retries must be a non-negative integer")

    if isinstance(intent, dict):
        intent = IntentSpec.from_mapping(intent)
    if not isinstance(intent, IntentSpec):
        raise TypeError("intent must be IntentSpec or a mapping")
    intent.validate()

    seed = dict(initial_artifacts or {})
    runtime.artifacts.seed(seed)
    excluded = set(intent.excluded_processes)
    attempts: list[dict] = []

    for revision in range(max_replans + 1):
        current_intent = replace(intent, excluded_processes=tuple(sorted(excluded)))
        plan = planner.plan_intent(current_intent, runtime.workers.capabilities)
        run = runtime.execute(
            plan,
            initial_artifacts=seed,
            max_retries=max_retries,
            approval_evidence=approval_evidence,
        )
        attempts.append({
            "revision": revision,
            "excluded_processes": sorted(excluded),
            "plan": plan,
            "run": run,
        })

        if run.get("status") == "ACCEPTED":
            return {
                "schema": "GENESIS-INTENT-EXECUTION-0.8",
                "status": "ACCEPTED",
                "intent_id": intent.intent_id,
                "attempts": attempts,
                "final_run": run,
            }

        failed = {
            process_id
            for process_id, task in run.get("tasks", {}).items()
            if task.get("status") == "FAILED"
        }
        # A blocked plan, missing approval, absent capability, or partial run
        # without a concrete failed implementation is not safely auto-retryable.
        if not failed or revision >= max_replans:
            break
        if failed <= excluded:
            break
        excluded.update(failed)

    final_run = attempts[-1]["run"] if attempts else {"status": "BLOCKED"}
    return {
        "schema": "GENESIS-INTENT-EXECUTION-0.8",
        "status": final_run.get("status", "BLOCKED"),
        "intent_id": intent.intent_id,
        "attempts": attempts,
        "final_run": final_run,
    }


__all__ = ["execute_intent"]
