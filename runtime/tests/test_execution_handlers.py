import json
import tempfile
import unittest
from pathlib import Path
from execution_handlers import build_handlers, handlers_for_plan
from dependency_planner import DependencyPlanner
from orchestrator import Orchestrator


class ExecutionHandlerTests(unittest.TestCase):
    def test_write_text_creates_real_artifact_and_returns_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = DependencyPlanner([{
                "id": "make", "depends_on": [], "action": "write_text",
                "parameters": {"path": "deliverables/scene.txt", "content": "GENESIS scene"}
            }]).plan(["make"])
            handlers = handlers_for_plan(plan, temp)
            report = Orchestrator(handlers).execute(plan)
            self.assertEqual(report["execution_state"], "COMPLETED")
            artifact = Path(report["operation_results"]["make"]["result"]["artifact_path"])
            self.assertEqual(artifact.read_text(encoding="utf-8"), "GENESIS scene")
            self.assertEqual(len(report["operation_results"]["make"]["result"]["artifact_sha256"]), 64)

    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            handler = build_handlers(temp)["write_text"]
            with self.assertRaisesRegex(ValueError, "escapes"):
                handler({"parameters": {"path": "../outside.txt", "content": "x"}}, {})

    def test_rejects_unregistered_action(self):
        plan = DependencyPlanner([{
            "id": "x", "depends_on": [], "action": "run_shell"
        }]).plan(["x"])
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "unsupported action"):
                handlers_for_plan(plan, temp)


if __name__ == "__main__":
    unittest.main()
