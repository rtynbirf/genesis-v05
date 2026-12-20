#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for GENESIS process ontology and DAG planner v0.6."""
import unittest

from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog, ProcessSpec


CAPS = {"research", "writing", "visual", "audio", "animation", "render", "release"}


class TestDAGPlanner(unittest.TestCase):
    def setUp(self):
        self.catalog = ProcessCatalog()
        self.planner = DAGPlanner(self.catalog)
        rows = [
            ProcessSpec("research", (), ("science_card",), "research", 1),
            ProcessSpec("write", ("science_card",), ("screenplay",), "writing", 1),
            ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1, resources=("visual",)),
            ProcessSpec("voice", ("screenplay",), ("voice_track",), "audio", 1, resources=("audio",)),
            ProcessSpec("animate", ("storyboard", "voice_track"), ("animatic",), "animation", 2, resources=("gpu",)),
            ProcessSpec("render", ("animatic",), ("master_video",), "render", 2, resources=("gpu",)),
        ]
        for row in rows:
            self.catalog.upsert(row, "test catalog setup")

    def test_builds_dag_and_parallel_frontier(self):
        plan = self.planner.plan(
            GoalSpec("cartoon-master", ("master_video",)), CAPS,
            max_parallel=3,
        )
        self.assertEqual(plan["status"], "READY")
        self.assertIn(["storyboard", "voice"], plan["batches"])
        self.assertEqual(plan["batches"][-2:], [["animate"], ["render"]])
        self.assertEqual(len(plan["edges"]), 6)

    def test_resource_lock_prevents_parallel_gpu_tasks(self):
        self.catalog.upsert(
            ProcessSpec("thumbnail", (), ("thumbnail",), "visual", 1, resources=("gpu",)),
            "add thumbnail operation",
        )
        plan = self.planner.plan(
            GoalSpec("two-outputs", ("master_video", "thumbnail")), CAPS,
            max_parallel=5,
        )
        self.assertEqual(plan["status"], "READY")
        for batch in plan["batches"]:
            gpu_tasks = [
                n["process_id"] for n in plan["nodes"]
                if n["process_id"] in batch and "gpu" in n["resources"]
            ]
            self.assertLessEqual(len(gpu_tasks), 1)

    def test_missing_executor_is_explicit_blocker(self):
        plan = self.planner.plan(
            GoalSpec("cartoon-master", ("master_video",)),
            CAPS - {"render"},
        )
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertIn("missing capability", plan["capability_gaps"][0]["reason"])

    def test_failed_process_triggers_alternative_replan(self):
        self.catalog.upsert(
            ProcessSpec("render-fallback", ("animatic",), ("master_video",), "release", 3),
            "register alternate renderer",
        )
        first = self.planner.plan(
            GoalSpec("cartoon-master", ("master_video",)), CAPS
        )
        self.assertIn("render", [n["process_id"] for n in first["nodes"]])
        second = self.planner.replan(
            GoalSpec("cartoon-master", ("master_video",)), CAPS,
            failed_processes={"render"},
        )
        self.assertEqual(second["status"], "READY")
        self.assertIn("render-fallback", [n["process_id"] for n in second["nodes"]])
        self.assertNotIn("render", [n["process_id"] for n in second["nodes"]])

    def test_cycle_is_reported_not_hidden(self):
        cycle = ProcessCatalog()
        cycle.upsert(ProcessSpec("a", ("b",), ("a",), "research"), "add a")
        cycle.upsert(ProcessSpec("b", ("a",), ("b",), "writing"), "add b")
        plan = DAGPlanner(cycle).plan(
            GoalSpec("cycle", ("a",)), {"research", "writing"}
        )
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertIn("cycle", plan["capability_gaps"][0]["reason"])

    def test_budget_is_enforced(self):
        plan = self.planner.plan(
            GoalSpec("cartoon-master", ("master_video",)), CAPS, max_cost=2
        )
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertEqual(plan["reason"], "budget_exceeded")

    def test_catalog_can_replace_and_remove_processes(self):
        replaced = self.catalog.upsert(
            ProcessSpec("render", ("animatic",), ("master_video",), "render", 0.5),
            "replace renderer after benchmark",
        )
        self.assertTrue(replaced["replaced"])
        removed = self.catalog.remove("render", "retire renderer")
        self.assertTrue(removed["accepted"])
        self.assertGreaterEqual(len(self.catalog.history), 8)


    def test_structured_intent_compiles_into_goal_directed_dag(self):
        intent = {
            "intent_id": "intent-cartoon-001",
            "objective": "Produce a verified animated short",
            "required_outputs": ["master_video"],
            "constraints": {"max_cost": 10, "max_parallel": 3},
            "required_approvals": ["creative_signoff"],
            "acceptance_criteria": {"video": "playable", "audio": "synced"},
            "preferences": {"visual_style": "2D"},
        }
        plan = self.planner.plan_intent(intent, CAPS)
        self.assertEqual(plan["status"], "READY")
        self.assertEqual(plan["intent_id"], "intent-cartoon-001")
        self.assertEqual(plan["objective"], "Produce a verified animated short")
        self.assertEqual(plan["required_approvals"], ["creative_signoff"])
        self.assertEqual(plan["acceptance_criteria"]["video"], "playable")

    def test_intent_rejects_unhandled_hard_constraints(self):
        with self.assertRaisesRegex(ValueError, "unsupported constraints"):
            IntentSpec.from_mapping({
                "intent_id": "unsafe",
                "objective": "Do something",
                "required_outputs": ["master_video"],
                "constraints": {"skip_verification": True},
            })

    def test_intent_reports_capability_gap_without_inventing_worker(self):
        plan = self.planner.plan_intent({
            "intent_id": "intent-no-renderer",
            "objective": "Produce a master video",
            "required_outputs": ["master_video"],
        }, CAPS - {"render"})
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertEqual(plan["intent_id"], "intent-no-renderer")
        self.assertTrue(plan["capability_gaps"])


    def test_intent_rejects_malformed_types_without_coercion(self):
        with self.assertRaisesRegex(ValueError, "list of strings"):
            IntentSpec.from_mapping({
                "intent_id": "bad-output",
                "objective": "Produce something",
                "required_outputs": [123],
            })
        with self.assertRaisesRegex(ValueError, "max_parallel must be an integer"):
            IntentSpec.from_mapping({
                "intent_id": "bad-budget",
                "objective": "Produce something",
                "required_outputs": ["master_video"],
                "constraints": {"max_parallel": 1.5},
            })


if __name__ == "__main__":
    unittest.main(verbosity=2)
