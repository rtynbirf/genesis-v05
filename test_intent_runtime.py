import json
import tempfile
import time as _time
import unittest
from pathlib import Path

from intent_runtime import ContractError, IntentRuntime, Task, builtin_handlers


def intent(tasks):
    return {
        "intent_id": "test-1",
        "objective": "exercise runtime",
        "required_outputs": [tasks[-1]["task_id"]],
        "tasks": tasks,
    }


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.runtime = IntentRuntime(builtin_handlers())

    def test_linear_dag_executes_and_emits_artifacts(self):
        run = self.runtime.execute(
            self.runtime.from_intent(
                intent(
                    [
                        {"task_id": "a", "capability": "core.emit", "inputs": {"value": "story"}},
                        {
                            "task_id": "b",
                            "capability": "core.manifest",
                            "depends_on": ["a"],
                            "inputs": {"title": "Pilot"},
                            "acceptance": {"type": "object", "required_keys": ["title", "sections"]},
                        },
                    ]
                )
            )
        )
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.tasks["b"].status, "ACCEPTED")
        self.assertEqual(run.artifacts["b"].content["sections"], ["story"])

    def test_cycle_is_rejected_before_execution(self):
        with self.assertRaisesRegex(ContractError, "cycle"):
            self.runtime.from_intent(
                intent(
                    [
                        {"task_id": "a", "capability": "core.emit", "depends_on": ["b"]},
                        {"task_id": "b", "capability": "core.emit", "depends_on": ["a"]},
                    ]
                )
            )

    def test_required_output_must_reference_a_task(self):
        bad = intent([{"task_id": "a", "capability": "core.emit"}])
        bad["required_outputs"] = ["missing"]
        with self.assertRaisesRegex(ContractError, "required output tasks"):
            self.runtime.from_intent(bad)

    def test_failed_required_output_prevents_run_pass(self):
        run = self.runtime.execute(
            self.runtime.from_intent(intent([{"task_id": "a", "capability": "not.registered"}]))
        )
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertTrue(any(e["kind"] == "OUTPUTS_MISSING" for e in run.events))

    def test_unknown_dependency_is_rejected(self):
        with self.assertRaisesRegex(ContractError, "unknown task"):
            self.runtime.from_intent(
                intent([{"task_id": "a", "capability": "core.emit", "depends_on": ["missing"]}])
            )

    def test_missing_capability_fails_closed(self):
        run = self.runtime.execute(
            self.runtime.from_intent(intent([{"task_id": "a", "capability": "not.registered"}]))
        )
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertEqual(run.tasks["a"].status, "FAILED")

    def test_failed_parent_blocks_descendant(self):
        run = self.runtime.execute(
            self.runtime.from_intent(
                intent(
                    [
                        {"task_id": "a", "capability": "not.registered"},
                        {"task_id": "b", "capability": "core.manifest", "depends_on": ["a"]},
                    ]
                )
            )
        )
        self.assertEqual(run.tasks["b"].status, "BLOCKED")

    def test_fallback_is_recorded_and_used(self):
        def fail(_inputs, _parents):
            raise RuntimeError("seeded defect")

        handlers = builtin_handlers()
        handlers["test.fail"] = fail
        runtime = IntentRuntime(handlers)
        run = runtime.execute(
            runtime.from_intent(
                intent(
                    [
                        {
                            "task_id": "a",
                            "capability": "test.fail",
                            "fallback_capability": "core.emit",
                            "inputs": {"value": "recovered"},
                        }
                    ]
                )
            )
        )
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["a"].content, "recovered")
        self.assertTrue(any(e["kind"] == "TASK_RECOVERED" for e in run.events))

    def test_artifact_store_is_content_addressed(self):
        with tempfile.TemporaryDirectory() as directory:
            runtime = IntentRuntime(builtin_handlers(), directory)
            run = runtime.execute(
                runtime.from_intent(
                    intent([{"task_id": "a", "capability": "core.emit", "inputs": {"value": "same"}}])
                )
            )
            artifact = next(iter(run.artifacts.values()))
            self.assertTrue((Path(directory) / f"{artifact.artifact_id}.json").exists())

    def test_acceptance_rejects_bad_output(self):
        run = self.runtime.execute(
            self.runtime.from_intent(
                intent(
                    [
                        {
                            "task_id": "a",
                            "capability": "core.emit",
                            "inputs": {"value": "not-object"},
                            "acceptance": {"type": "object"},
                        }
                    ]
                )
            )
        )
        self.assertEqual(run.tasks["a"].status, "FAILED")

    def test_parallel_frontiers_groups_independent_tasks(self):
        tasks = {
            "a": Task("a", "core.emit"),
            "b": Task("b", "core.emit"),
            "c": Task("c", "core.merge", depends_on=["a", "b"]),
        }
        waves = IntentRuntime.parallel_frontiers(tasks)
        self.assertEqual(waves[0], ["a", "b"])
        self.assertEqual(waves[1], ["c"])
        run = self.runtime.from_intent(
            intent(
                [
                    {"task_id": "a", "capability": "core.emit", "inputs": {"value": 1}},
                    {"task_id": "b", "capability": "core.emit", "inputs": {"value": 2}},
                    {"task_id": "c", "capability": "core.merge", "depends_on": ["a", "b"]},
                ]
            )
        )
        plan = next(e for e in run.events if e["kind"] == "PLAN_VALIDATED")
        self.assertEqual(plan["parallel_frontiers"][0], ["a", "b"])
        self.assertEqual(plan["parallel_frontiers"][1], ["c"])

    def test_concurrent_wave_executes_independent_tasks(self):
        seen = []

        def tag(inputs, _parents):
            seen.append(inputs["value"])
            return inputs["value"]

        handlers = builtin_handlers()
        handlers["test.tag"] = tag
        runtime = IntentRuntime(handlers)
        run = runtime.execute(
            runtime.from_intent(
                intent(
                    [
                        {"task_id": "a", "capability": "test.tag", "inputs": {"value": "A"}},
                        {"task_id": "b", "capability": "test.tag", "inputs": {"value": "B"}},
                        {
                            "task_id": "c",
                            "capability": "core.merge",
                            "depends_on": ["a", "b"],
                            "acceptance": {"type": "object"},
                        },
                    ]
                )
            )
        )
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(set(seen), {"A", "B"})
        self.assertTrue(any(e["kind"] == "WAVE_STARTED" for e in run.events))
        self.assertTrue(any(e["kind"] == "WAVE_FINISHED" for e in run.events))

    def test_unsupported_schema_is_rejected(self):
        payload = intent([{"task_id": "a", "capability": "core.emit", "inputs": {"value": 1}}])
        payload["schema"] = "genesis.intent.v999"
        with self.assertRaisesRegex(ContractError, "unsupported intent schema"):
            self.runtime.from_intent(payload)

    def test_task_timeout_fails_closed(self):
        def slow(inputs, _parents):
            _time.sleep(2.0)
            return inputs.get("value")

        handlers = builtin_handlers()
        handlers["test.slow"] = slow
        runtime = IntentRuntime(handlers)
        run = runtime.execute(
            runtime.from_intent(
                intent(
                    [
                        {
                            "task_id": "a",
                            "capability": "test.slow",
                            "inputs": {"value": "x"},
                            "timeout_s": 0.05,
                        }
                    ]
                )
            )
        )
        self.assertEqual(run.tasks["a"].status, "FAILED")
        self.assertIn("timeout", run.tasks["a"].error or "")
        self.assertEqual(run.verdict, "PARTIAL")

    def test_duration_ms_recorded_on_success(self):
        run = self.runtime.execute(
            self.runtime.from_intent(
                intent([{"task_id": "a", "capability": "core.emit", "inputs": {"value": "fast"}}])
            )
        )
        accepted = [e for e in run.events if e["kind"] == "TASK_ACCEPTED"]
        self.assertTrue(accepted)
        self.assertIn("duration_ms", accepted[0])
        self.assertIsInstance(accepted[0]["duration_ms"], int)


class ResumeTests(unittest.TestCase):
    def test_resume_skips_already_accepted_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "arts"
            journal = Path(directory) / "journal.jsonl"
            runtime = IntentRuntime(builtin_handlers(), store, journal)
            payload = intent(
                [
                    {"task_id": "a", "capability": "core.emit", "inputs": {"value": "story"}},
                    {
                        "task_id": "b",
                        "capability": "core.manifest",
                        "depends_on": ["a"],
                        "inputs": {"title": "Pilot"},
                        "acceptance": {"type": "object", "required_keys": ["title", "sections"]},
                    },
                ]
            )
            first = runtime.execute(runtime.from_intent(payload), resume=False)
            self.assertEqual(first.verdict, "PASS")
            second = runtime.execute(runtime.from_intent(payload), resume=True)
            self.assertEqual(second.verdict, "PASS")
            self.assertTrue(any(e["kind"] == "TASK_RESUMED" for e in second.events))
            self.assertTrue(any(e["kind"] == "TASK_SKIPPED_RESUME" for e in second.events))
            self.assertTrue(journal.exists())
            lines = journal.read_text(encoding="utf-8").strip().splitlines()
            self.assertGreaterEqual(len(lines), 2)

    def test_tampered_artifact_is_not_resumed(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "arts"
            runtime = IntentRuntime(builtin_handlers(), store)
            payload = intent(
                [{"task_id": "a", "capability": "core.emit", "inputs": {"value": "clean"}}]
            )
            first = runtime.execute(runtime.from_intent(payload), resume=False)
            art = first.artifacts["a"]
            path = store / f"{art.artifact_id}.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["content"] = "tampered"
            path.write_text(json.dumps(data), encoding="utf-8")
            second = runtime.execute(runtime.from_intent(payload), resume=True)
            self.assertEqual(second.tasks["a"].status, "ACCEPTED")
            self.assertFalse(any(e["kind"] == "TASK_RESUMED" for e in second.events))


if __name__ == "__main__":
    unittest.main()
