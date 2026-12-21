import json
import tempfile
import unittest
from pathlib import Path

from intent_runtime import ContractError, IntentRuntime, builtin_handlers


def intent(tasks):
    return {"intent_id": "test-1", "objective": "exercise runtime",
            "required_outputs": [tasks[-1]["task_id"]], "tasks": tasks}


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.runtime = IntentRuntime(builtin_handlers())

    def test_linear_dag_executes_and_emits_artifacts(self):
        run = self.runtime.execute(self.runtime.from_intent(intent([
            {"task_id": "a", "capability": "core.emit", "inputs": {"value": "story"}},
            {"task_id": "b", "capability": "core.manifest", "depends_on": ["a"],
             "inputs": {"title": "Pilot"}, "acceptance": {"type": "object", "required_keys": ["title", "sections"]}}
        ])))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.tasks["b"].status, "ACCEPTED")
        self.assertEqual(run.artifacts["b"].content["sections"], ["story"])

    def test_cycle_is_rejected_before_execution(self):
        with self.assertRaisesRegex(ContractError, "cycle"):
            self.runtime.from_intent(intent([
                {"task_id": "a", "capability": "core.emit", "depends_on": ["b"]},
                {"task_id": "b", "capability": "core.emit", "depends_on": ["a"]}
            ]))

    def test_required_output_must_reference_a_task(self):
        bad = intent([{"task_id": "a", "capability": "core.emit"}])
        bad["required_outputs"] = ["missing"]
        with self.assertRaisesRegex(ContractError, "required output tasks"):
            self.runtime.from_intent(bad)

    def test_failed_required_output_prevents_run_pass(self):
        run = self.runtime.execute(self.runtime.from_intent(intent([
            {"task_id": "a", "capability": "not.registered"}
        ])))
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertTrue(any(e["kind"] == "OUTPUTS_MISSING" for e in run.events))

    def test_unknown_dependency_is_rejected(self):
        with self.assertRaisesRegex(ContractError, "unknown task"):
            self.runtime.from_intent(intent([
                {"task_id": "a", "capability": "core.emit", "depends_on": ["missing"]}
            ]))

    def test_missing_capability_fails_closed(self):
        run = self.runtime.execute(self.runtime.from_intent(intent([
            {"task_id": "a", "capability": "not.registered"}
        ])))
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertEqual(run.tasks["a"].status, "FAILED")

    def test_failed_parent_blocks_descendant(self):
        run = self.runtime.execute(self.runtime.from_intent(intent([
            {"task_id": "a", "capability": "not.registered"},
            {"task_id": "b", "capability": "core.manifest", "depends_on": ["a"]}
        ])))
        self.assertEqual(run.tasks["b"].status, "BLOCKED")

    def test_fallback_is_recorded_and_used(self):
        def fail(_inputs, _parents):
            raise RuntimeError("seeded defect")
        handlers = builtin_handlers()
        handlers["test.fail"] = fail
        runtime = IntentRuntime(handlers)
        run = runtime.execute(runtime.from_intent(intent([
            {"task_id": "a", "capability": "test.fail", "fallback_capability": "core.emit",
             "inputs": {"value": "recovered"}}
        ])))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["a"].content, "recovered")
        self.assertTrue(any(e["kind"] == "TASK_RECOVERED" for e in run.events))

    def test_artifact_store_is_content_addressed(self):
        with tempfile.TemporaryDirectory() as directory:
            runtime = IntentRuntime(builtin_handlers(), directory)
            run = runtime.execute(runtime.from_intent(intent([
                {"task_id": "a", "capability": "core.emit", "inputs": {"value": "same"}}
            ])))
            artifact = next(iter(run.artifacts.values()))
            self.assertTrue((Path(directory) / f"{artifact.artifact_id}.json").exists())

    def test_acceptance_rejects_bad_output(self):
        run = self.runtime.execute(self.runtime.from_intent(intent([
            {"task_id": "a", "capability": "core.emit", "inputs": {"value": "not-object"},
             "acceptance": {"type": "object"}}
        ])))
        self.assertEqual(run.tasks["a"].status, "FAILED")


if __name__ == "__main__":
    unittest.main()
