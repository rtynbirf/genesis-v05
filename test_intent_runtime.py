import json
import tempfile
import time as _time
import unittest
from hashlib import sha256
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

    def test_duration_ms_recorded_on_success(self):
        run = self.runtime.execute(
            self.runtime.from_intent(
                intent([{"task_id": "a", "capability": "core.emit", "inputs": {"value": "fast"}}])
            )
        )
        accepted = [e for e in run.events if e["kind"] == "TASK_ACCEPTED"]
        self.assertTrue(accepted)
        self.assertIn("duration_ms", accepted[0])

    def test_blob_artifact_is_content_addressed(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "arts"
            runtime = IntentRuntime(builtin_handlers(), store)
            run = runtime.execute(
                runtime.from_intent(
                    intent(
                        [
                            {
                                "task_id": "a",
                                "capability": "core.emit_blob",
                                "inputs": {"text": "frame-bytes", "label": "demo"},
                                "acceptance": {"type": "object", "required_keys": ["label", "size"]},
                            }
                        ]
                    )
                )
            )
            self.assertEqual(run.verdict, "PASS")
            art = run.artifacts["a"]
            self.assertIsNotNone(art.blob_relpath)
            blob_path = store / art.blob_relpath
            self.assertTrue(blob_path.exists())
            self.assertEqual(blob_path.read_bytes(), b"frame-bytes")
            self.assertEqual(art.content_hash, sha256(b"frame-bytes").hexdigest())

    def test_blob_resume_rejects_tampered_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "arts"
            runtime = IntentRuntime(builtin_handlers(), store)
            payload = intent(
                [
                    {
                        "task_id": "a",
                        "capability": "core.emit_blob",
                        "inputs": {"text": "clean-blob"},
                        "acceptance": {"type": "object", "required_keys": ["label", "size"]},
                    }
                ]
            )
            first = runtime.execute(runtime.from_intent(payload), resume=False)
            art = first.artifacts["a"]
            (store / art.blob_relpath).write_bytes(b"TAMPERED")
            second = runtime.execute(runtime.from_intent(payload), resume=True)
            self.assertFalse(any(e["kind"] == "TASK_RESUMED" for e in second.events))
            self.assertEqual(second.tasks["a"].status, "ACCEPTED")
            self.assertEqual((store / second.artifacts["a"].blob_relpath).read_bytes(), b"clean-blob")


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


class GateCapabilityRuntimeTests(unittest.TestCase):
    def test_gate_decision_is_registered_and_binds_parent_evidence(self):
        handlers = builtin_handlers()
        self.assertIn("core.gate_decide", handlers)
        payload = intent([
            {"task_id": "charter", "capability": "core.emit",
             "inputs": {"value": {"approved_scope": "fixture"}}},
            {"task_id": "G01", "capability": "core.gate_decide",
             "depends_on": ["charter"],
             "inputs": {"gate_id": "G01", "decision": "APPROVED",
                        "evidence_map": {"charter": "charter"},
                        "required_evidence": ["charter"], "decided_by": "qa"},
             "output_type": "gate.decision",
             "acceptance": {"type": "object",
                            "required_keys": ["kind", "gate_id", "decision", "evidence_hashes"]}},
        ])
        run = IntentRuntime(handlers).execute(IntentRuntime.from_intent(payload))
        self.assertEqual(run.verdict, "PASS")
        record = run.artifacts["G01"].content
        self.assertEqual(record["kind"], "gate.decision")
        self.assertEqual(record["decision"], "APPROVED")
        self.assertEqual(record["evidence_hashes"]["charter"],
                         run.artifacts["charter"].content_hash)

    def test_approved_gate_without_required_evidence_fails_closed(self):
        payload = intent([
            {"task_id": "G01", "capability": "core.gate_decide",
             "inputs": {"gate_id": "G01", "decision": "APPROVED",
                        "required_evidence": ["charter"]},
             "output_type": "gate.decision"},
        ])
        run = IntentRuntime(builtin_handlers()).execute(IntentRuntime.from_intent(payload))
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertEqual(run.tasks["G01"].status, "FAILED")
        self.assertIn("charter", run.tasks["G01"].error or "")
