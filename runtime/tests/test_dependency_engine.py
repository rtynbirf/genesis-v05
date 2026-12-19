import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_engine import DependencyEngine, PlanError


class DependencyEngineTests(unittest.TestCase):
    def test_builds_parallel_waves_and_respects_dependencies(self):
        plan = {
            "plan_id": "scene-001", "goal": "produce verified scene",
            "processes": [
                {"process_id": "A", "requires": []},
                {"process_id": "B", "requires": ["A"]},
                {"process_id": "C", "requires": ["A"]},
                {"process_id": "D", "requires": ["B", "C"]},
            ],
        }
        result = DependencyEngine(plan).compile()
        self.assertEqual(result["parallel_waves"], [
            {"wave": 1, "processes": ["A"]},
            {"wave": 2, "processes": ["B", "C"]},
            {"wave": 3, "processes": ["D"]},
        ])
        self.assertEqual(result["execution_order"], ["A", "B", "C", "D"])
        self.assertEqual(result["parallelism_width"], 2)

    def test_rejects_unresolved_dependency(self):
        with self.assertRaisesRegex(PlanError, "unresolved dependencies"):
            DependencyEngine({"processes": [
                {"process_id": "A", "requires": ["MISSING"]}
            ]})

    def test_rejects_cycle_with_path(self):
        engine = DependencyEngine({"processes": [
            {"process_id": "A", "requires": ["C"]},
            {"process_id": "B", "requires": ["A"]},
            {"process_id": "C", "requires": ["B"]},
        ]})
        with self.assertRaisesRegex(PlanError, "dependency cycle"):
            engine.compile()

    def test_rejects_duplicate_and_self_dependency(self):
        with self.assertRaisesRegex(PlanError, "duplicate process_id"):
            DependencyEngine({"processes": [
                {"process_id": "A"}, {"process_id": "A"}
            ]})
        with self.assertRaisesRegex(PlanError, "self dependency"):
            DependencyEngine({"processes": [
                {"process_id": "A", "requires": ["A"]}
            ]})

    def test_empty_plan_is_valid_and_deterministic(self):
        result = DependencyEngine({"plan_id": "empty", "processes": []}).compile()
        self.assertEqual(result["process_count"], 0)
        self.assertEqual(result["parallel_waves"], [])


if __name__ == "__main__":
    unittest.main()
