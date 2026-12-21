import tempfile
import unittest
from pathlib import Path

from GENESIS.runtime.intent_engine import ContractError, Intent, IntentRuntime, Task


def echo(task, parents):
    return {"task": task.task_id, "input": task.inputs, "parents": sorted(parents)}


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.intent = Intent("demo-1", "produce a verified storyboard", ["storyboard"])
        self.tasks = [
            Task("brief", "echo", output_type="brief"),
            Task("boards", "echo", depends_on=["brief"], output_type="storyboard"),
        ]
        self.runtime = IntentRuntime({"echo": echo})

    def test_deterministic_topological_plan(self):
        plan = self.runtime.plan(self.intent, list(reversed(self.tasks)))
        self.assertEqual([t.task_id for t in plan], ["brief", "boards"])

    def test_cycle_rejected(self):
        tasks = [Task("a", "echo", depends_on=["b"]), Task("b", "echo", depends_on=["a"])]
        with self.assertRaises(ContractError):
            self.runtime.plan(self.intent, tasks)

    def test_missing_dependency_rejected(self):
        with self.assertRaises(ContractError):
            self.runtime.plan(self.intent, [Task("a", "echo", depends_on=["missing"], output_type="storyboard")])

    def test_unknown_capability_rejected(self):
        with self.assertRaisesRegex(ContractError, "unregistered capabilities"):
            IntentRuntime({}).plan(self.intent, self.tasks)

    def test_success_and_artifact_provenance(self):
        run = self.runtime.execute(self.intent, self.tasks)
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["boards"].parents, [run.artifacts["brief"].artifact_id])

    def test_failure_blocks_descendants(self):
        def fail(task, parents):
            raise RuntimeError("seeded failure")
        tasks = [Task("a", "fail", output_type="brief"), Task("b", "echo", ["a"], output_type="storyboard")]
        run = IntentRuntime({"fail": fail, "echo": echo}).execute(self.intent, tasks)
        self.assertEqual(run.verdict, "FAIL")
        self.assertEqual(run.states, {"a": "FAILED", "b": "BLOCKED"})

    def test_artifacts_are_persisted(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = IntentRuntime({"echo": echo}, tmp).execute(self.intent, self.tasks)
            self.assertEqual(run.verdict, "PASS")
            self.assertEqual(len(list(Path(tmp).glob("*.json"))), 2)

    def test_invalid_intent_rejected(self):
        with self.assertRaises(ContractError):
            Intent.from_dict({"intent_id": "", "objective": "x", "required_outputs": ["x"]})


if __name__ == "__main__":
    unittest.main()
