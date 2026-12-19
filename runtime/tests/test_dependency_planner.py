import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_planner import DependencyPlanner, PlanningError


class DependencyPlannerTests(unittest.TestCase):
    def setUp(self):
        self.planner = DependencyPlanner([
            {"id": "brief", "depends_on": [], "capabilities": ["analysis"]},
            {"id": "design", "depends_on": ["brief"], "capabilities": ["design"]},
            {"id": "story", "depends_on": ["brief"], "capabilities": ["writing"]},
            {"id": "scene", "depends_on": ["design", "story"], "resources": ["render-farm"]},
            {"id": "delivery", "depends_on": ["scene"]},
            {"id": "unused", "depends_on": []},
        ])

    def test_builds_target_closure_and_parallel_waves_deterministically(self):
        plan = self.planner.plan(["delivery"], ["analysis", "design", "writing"], ["render-farm"])
        self.assertEqual(plan["parallel_waves"],
                         [["brief"], ["design", "story"], ["scene"], ["delivery"]])
        self.assertNotIn("unused", [row["id"] for row in plan["operations"]])
        self.assertEqual(plan["plan_state"], "READY_FOR_ORCHESTRATION")
        self.assertEqual(plan["execution_claim"], "NONE")
        self.assertTrue(all(row["execution_state"] == "PLANNED_NOT_EXECUTED"
                            for row in plan["operations"]))

    def test_missing_capability_or_resource_blocks_plan_without_hiding_dependencies(self):
        plan = self.planner.plan(["delivery"], ["analysis", "design"], [])
        self.assertEqual(plan["plan_state"], "BLOCKED")
        self.assertEqual([x["operation_id"] for x in plan["blocked"]], ["scene", "story"])
        self.assertEqual(plan["parallel_waves"][0], ["brief"])

    def test_multiple_targets_share_common_dependencies(self):
        plan = self.planner.plan(["design", "story"], ["analysis", "design", "writing"])
        self.assertEqual(plan["parallel_waves"], [["brief"], ["design", "story"]])
        self.assertEqual(len([x for x in plan["operations"] if x["id"] == "brief"]), 1)

    def test_unknown_dependency_and_target_are_rejected(self):
        with self.assertRaises(PlanningError):
            DependencyPlanner([{"id": "a", "depends_on": ["missing"]}])
        with self.assertRaises(PlanningError):
            self.planner.plan(["missing"])

    def test_cycle_is_detected(self):
        cyclic = DependencyPlanner([
            {"id": "a", "depends_on": ["c"]},
            {"id": "b", "depends_on": ["a"]},
            {"id": "c", "depends_on": ["b"]},
        ])
        with self.assertRaisesRegex(PlanningError, "cycle"):
            cyclic.plan(["c"])

    def test_duplicate_ids_and_duplicate_dependencies_are_rejected(self):
        with self.assertRaises(PlanningError):
            DependencyPlanner([{"id": "a"}, {"id": "a"}])
        with self.assertRaises(PlanningError):
            DependencyPlanner([{"id": "a"}, {"id": "b", "depends_on": ["a", "a"]}])


if __name__ == "__main__":
    unittest.main()
