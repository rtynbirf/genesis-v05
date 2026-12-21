#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for GENESIS v0.8 intent-preserving recovery."""
import unittest

from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog, ProcessSpec
from runtime_v06 import ExecutionEngine, WorkerRegistry
from intent_runtime_v08 import execute_intent


class IntentRecoveryTests(unittest.TestCase):
    def make_system(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("prepare", (), ("prepared",), "prepare"),
            "test setup",
        )
        catalog.upsert(
            ProcessSpec("render-primary", ("prepared",), ("master_video",), "primary"),
            "test setup",
        )
        workers = WorkerRegistry()
        workers.register("prepare", lambda _: {"prepared": {"ok": True}})
        workers.register(
            "primary",
            lambda _: (_ for _ in ()).throw(RuntimeError("renderer unavailable")),
        )
        planner = DAGPlanner(catalog)
        runtime = ExecutionEngine(catalog, workers)
        return catalog, workers, planner, runtime

    def test_recovery_preserves_acceptance_and_approval_contract(self):
        catalog, workers, planner, runtime = self.make_system()
        catalog.upsert(
            ProcessSpec("render-fallback", ("prepared",), ("master_video",), "fallback", cost=2),
            "register alternate renderer",
        )
        workers.register(
            "fallback",
            lambda x: {"master_video": {"codec": "h264", "source": x["prepared"]}},
        )
        intent = {
            "intent_id": "intent-001",
            "objective": "Produce a verified short film",
            "required_outputs": ["master_video"],
            "required_approvals": ["creative_signoff"],
            "acceptance_criteria": {
                "master_video": {
                    "type": "object",
                    "required_keys": ["codec"],
                    "non_empty": True,
                }
            },
        }

        blocked = execute_intent(
            planner, runtime, intent, max_replans=1, max_retries=0
        )
        self.assertEqual(blocked["status"], "BLOCKED")
        self.assertEqual(
            blocked["final_run"]["missing_approvals"], ["creative_signoff"]
        )

        accepted = execute_intent(
            planner, runtime, intent,
            max_replans=1, max_retries=0,
            approval_evidence={"creative_signoff"},
        )
        self.assertEqual(accepted["status"], "ACCEPTED")
        self.assertEqual(len(accepted["attempts"]), 2)
        second_plan = accepted["attempts"][1]["plan"]
        self.assertEqual(
            second_plan["acceptance_criteria"],
            intent["acceptance_criteria"],
        )
        self.assertEqual(
            second_plan["required_approvals"], ["creative_signoff"]
        )
        self.assertNotIn(
            "render-primary",
            [node["process_id"] for node in second_plan["nodes"]],
        )
        self.assertIn(
            "render-fallback",
            [node["process_id"] for node in second_plan["nodes"]],
        )

    def test_invalid_intent_is_rejected_before_execution(self):
        _, _, planner, runtime = self.make_system()
        with self.assertRaises(ValueError):
            execute_intent(
                planner, runtime,
                {"intent_id": "", "objective": "x", "required_outputs": ["master_video"]},
            )

    def test_no_retry_loop_for_missing_capability(self):
        _, workers, planner, runtime = self.make_system()
        workers._workers.pop("primary")
        workers._versions.pop("primary")
        result = execute_intent(
            planner, runtime,
            {"intent_id": "gap", "objective": "Produce video",
             "required_outputs": ["master_video"]},
            max_replans=3,
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(len(result["attempts"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
