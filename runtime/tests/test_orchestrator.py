import unittest
from dependency_planner import DependencyPlanner
from orchestrator import Orchestrator, OrchestrationError


class OrchestratorTests(unittest.TestCase):
    def make_plan(self):
        return DependencyPlanner([
            {"id": "seed", "depends_on": []},
            {"id": "left", "depends_on": ["seed"]},
            {"id": "right", "depends_on": ["seed"]},
            {"id": "join", "depends_on": ["left", "right"]},
        ]).plan(["join"])

    def test_executes_each_wave_and_returns_hashes_without_acceptance_claim(self):
        plan = self.make_plan()
        handlers = {key: (lambda op, prior, key=key: {"operation": key})
                    for key in ("seed", "left", "right", "join")}
        report = Orchestrator(handlers, max_workers=2).execute(plan)
        self.assertEqual(report["execution_state"], "COMPLETED")
        self.assertEqual(set(report["completed_operation_ids"]),
                         {"seed", "left", "right", "join"})
        self.assertEqual(report["acceptance_claim"], "NONE")
        self.assertTrue(all(len(row["result_sha256"]) == 64
                            for row in report["operation_results"].values()))

    def test_missing_handler_blocks_downstream_execution(self):
        plan = self.make_plan()
        report = Orchestrator({"seed": lambda op, prior: "ok"}).execute(plan)
        self.assertEqual(report["execution_state"], "INCOMPLETE")
        self.assertEqual(report["operation_results"]["left"]["state"], "BLOCKED")
        self.assertNotIn("join", report["operation_results"])

    def test_failed_handler_stops_downstream_waves(self):
        plan = self.make_plan()
        def fail(op, prior):
            raise RuntimeError("deliberate test failure")
        report = Orchestrator({
            "seed": lambda op, prior: "ok",
            "left": fail,
            "right": lambda op, prior: "ok",
            "join": lambda op, prior: "must not run",
        }).execute(plan)
        self.assertEqual(report["execution_state"], "INCOMPLETE")
        self.assertEqual(report["operation_results"]["left"]["state"], "FAILED")
        self.assertNotIn("join", report["operation_results"])

    def test_rejects_plan_that_claims_prior_execution(self):
        plan = self.make_plan()
        plan["execution_claim"] = "COMPLETED"
        with self.assertRaises(OrchestrationError):
            Orchestrator({"seed": lambda op, prior: "ok"}).execute(plan)


if __name__ == "__main__":
    unittest.main()
