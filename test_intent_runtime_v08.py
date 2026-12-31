#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end tests for GENESIS v0.11 Intent -> accepted artifact boundary."""
import shutil
import tempfile
import unittest
from pathlib import Path

from intent_runtime_v08 import execute_intent
from media_adapters_v07 import (
    BINARY_SCHEMA,
    BinaryArtifactStore,
    CommandMediaWorker,
)
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, WorkerRegistry
from visual_qa_v09 import VisualMediaQAWorker


class IntentRuntimeV08Tests(unittest.TestCase):
    def _system(self, qa_status="PASS"):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "fixture render",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "separate QA worker",
        )
        catalog.upsert(
            ProcessSpec(
                "package", ("master_video", "qa_report"),
                ("final_movie",), "package",
            ),
            "package only after QA",
        )
        workers = WorkerRegistry()
        workers.register(
            "render", lambda _: {"master_video": {"sha256": "video-sha", "uri": "movie.mp4"}},
            version="fixture-render-1",
        )
        workers.register(
            "qa",
            lambda values: {"qa_report": {
                "status": qa_status,
                "subject": values["master_video"]["sha256"],
                "evidence": "independent-fixture",
            }},
            version="fixture-qa-1",
        )
        workers.register(
            "package",
            lambda values: {"final_movie": {
                "master": values["master_video"],
                "qa": values["qa_report"],
            }},
            version="fixture-package-1",
        )
        return catalog, workers

    def test_one_call_intent_to_verified_final_artifact(self):
        catalog, workers = self._system()
        intent = {
            "intent_id": "movie-001",
            "objective": "Produce a structurally verified animated film",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {
                    "type": "object",
                    "required_keys": ["status", "subject", "evidence"],
                    "field_equals": {"status": "PASS"},
                }
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            registry = ArtifactRegistry(Path(tmp) / "registry")
            result = execute_intent(
                intent, catalog, workers, artifacts=registry,
                journal_path=Path(tmp) / "events.jsonl",
            )
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertIn("final_movie", result["final_artifacts"])
        self.assertEqual(
            [x["status"] for x in result["run"]["tasks"].values()],
            ["ACCEPTED", "ACCEPTED", "ACCEPTED"],
        )
        self.assertTrue(result["evidence"]["run_id"])

    def test_independent_qa_failure_never_promotes_final_artifact(self):
        catalog, workers = self._system(qa_status="FAIL")
        intent = {
            "intent_id": "movie-002",
            "objective": "Reject a defective movie",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
            },
        }
        result = execute_intent(intent, catalog, workers)
        self.assertNotEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["final_artifacts"], {})
        self.assertIsNone(result["run"]["artifacts"]["latest"].get("final_movie"))

    def test_intent_cannot_bypass_human_gate_with_caller_supplied_strings(self):
        catalog, workers = self._system()
        intent = {
            "intent_id": "approval-bypass-attempt",
            "objective": "Must remain blocked without authenticated human approval",
            "required_outputs": ["final_movie"],
            "required_approvals": ["creative_signoff", "rights_clearance"],
        }
        result = execute_intent(
            intent, catalog, workers,
            approval_evidence={"creative_signoff", "rights_clearance"},
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["final_artifacts"], {})
        self.assertEqual(result["run"]["tasks"], {})
        self.assertEqual(
            result["run"]["approval_evidence_status"],
            "UNAUTHENTICATED_CALLER_DECLARATIONS",
        )
        self.assertIn("cannot be authenticated", result["run"]["reason"])

    def test_missing_capability_is_blocked_before_execution(self):
        catalog, workers = self._system()
        workers = WorkerRegistry()
        result = execute_intent(
            {
                "intent_id": "movie-003",
                "objective": "Cannot run without renderer",
                "required_outputs": ["final_movie"],
            },
            catalog, workers,
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(result["run"])

    def _recoverable_system(self):
        """Two independent QA implementations behind one capability: a cheap broken
        one and a solid one. Recovery must replace the broken implementation."""
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "fixture render",
        )
        catalog.upsert(
            ProcessSpec("qa-flaky", ("master_video",), ("qa_report",), "qa-v1", cost=1.0),
            "cheap broken QA implementation",
        )
        catalog.upsert(
            ProcessSpec("qa-solid", ("master_video",), ("qa_report",), "qa-v2", cost=2.0),
            "solid QA implementation used by recovery",
        )
        catalog.upsert(
            ProcessSpec(
                "package", ("master_video", "qa_report"),
                ("final_movie",), "package",
            ),
            "package only after QA",
        )
        workers = WorkerRegistry()
        workers.register(
            "render", lambda _: {"master_video": {"sha256": "video-sha", "uri": "movie.mp4"}},
            version="fixture-render-1",
        )
        workers.register(
            "qa-v1",
            lambda _: (_ for _ in ()).throw(RuntimeError("flaky QA down")),
            version="fixture-qa-v1",
        )
        workers.register(
            "qa-v2",
            lambda values: {"qa_report": {
                "status": "PASS",
                "subject": values["master_video"]["sha256"],
                "evidence": "independent-fixture",
            }},
            version="fixture-qa-v2",
        )
        workers.register(
            "package",
            lambda values: {"final_movie": {
                "master": values["master_video"],
                "qa": values["qa_report"],
            }},
            version="fixture-package-1",
        )
        return catalog, workers

    def test_failed_implementation_is_replaced_and_intent_completes(self):
        catalog, workers = self._recoverable_system()
        intent = {
            "intent_id": "movie-004",
            "objective": "Recover by replacing the broken implementation",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
            },
        }
        result = execute_intent(intent, catalog, workers, max_replans=1)
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertIn("final_movie", result["final_artifacts"])
        recovery = result["recovery"]
        self.assertEqual(recovery["revisions"], 2)
        self.assertEqual(recovery["excluded_processes"], ["qa-flaky"])
        self.assertEqual(
            [a["run_status"] for a in recovery["attempts"]], ["FAILED", "ACCEPTED"]
        )
        # The published final movie consumed the SOLID QA verdict, not the broken one.
        self.assertEqual(result["final_artifacts"]["final_movie"]["value"]["qa"]["status"], "PASS")
        self.assertEqual(result["run"]["tasks"]["qa-solid"]["status"], "ACCEPTED")

    def test_recovery_without_replan_budget_stays_failed(self):
        catalog, workers = self._recoverable_system()
        intent = {
            "intent_id": "movie-005",
            "objective": "One-shot execution must not adapt",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
            },
        }
        result = execute_intent(intent, catalog, workers, max_replans=0)
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["final_artifacts"], {})
        self.assertEqual(result["recovery"]["revisions"], 1)
        self.assertEqual(result["recovery"]["excluded_processes"], [])


class IndependentCheckTests(unittest.TestCase):
    """v0.11 — witness checks re-read the final evidence; a non-PASS verdict
    (or a broken witness) rejects the envelope even after a runtime ACCEPT."""

    def _accepted_system(self):
        catalog, workers = IntentRuntimeV08Tests()._system()
        intent = {
            "intent_id": "movie-check-001",
            "objective": "Accepted run, then judged by witnesses",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
            },
        }
        return intent, catalog, workers

    def test_passing_witness_keeps_the_artifact_accepted(self):
        intent, catalog, workers = self._accepted_system()

        def witness(evidence):
            self.assertTrue(evidence["final_artifacts"]["final_movie"])
            return {"status": "PASS", "witness": "fixture"}

        result = execute_intent(intent, catalog, workers,
                                independent_checks=[witness])
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertIn("final_movie", result["final_artifacts"])

    def test_failing_witness_rejects_the_envelope(self):
        intent, catalog, workers = self._accepted_system()

        def witness(evidence):
            return {"status": "FAIL", "reason": "character never performed the action"}

        result = execute_intent(intent, catalog, workers,
                                independent_checks=[witness])
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["final_artifacts"], {})
        kinds = [b["kind"] for b in result["blockers"]]
        self.assertIn("independent_check_failed", kinds)
        failure = result["blockers"][0]["failures"][0]
        self.assertEqual(failure["check"], "witness")
        self.assertEqual(failure["verdict"]["status"], "FAIL")

    def test_broken_witness_is_a_failed_witness(self):
        intent, catalog, workers = self._accepted_system()

        def witness(evidence):
            raise RuntimeError("witness exploded")

        witness.check_name = "pixel-witness"
        result = execute_intent(intent, catalog, workers,
                                independent_checks=[witness])
        self.assertEqual(result["status"], "REJECTED")
        failure = result["blockers"][0]["failures"][0]
        self.assertEqual(failure["check"], "pixel-witness")
        self.assertIn("witness exploded", failure["error"])

    def test_unreadable_verdict_is_not_a_pass(self):
        intent, catalog, workers = self._accepted_system()

        def witness(evidence):
            return "looks fine"

        result = execute_intent(intent, catalog, workers,
                                independent_checks=[witness])
        self.assertEqual(result["status"], "REJECTED")


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg is not installed")
class VisualWitnessOnRealMediaTests(unittest.TestCase):
    """Real bytes: the pixel-statistical witness re-reads the final master
    produced through the real ffmpeg media worker and re-binds its SHA-256."""

    RENDER_PASS = ["ffmpeg", "-y", "-v", "error",
                   "-f", "lavfi", "-i", "testsrc2=size=64x48:rate=8:duration=1",
                   "-pix_fmt", "yuv420p", "{output}"]
    RENDER_BLACK = ["ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-i", "color=c=black:size=64x48:rate=8:duration=1",
                    "-pix_fmt", "yuv420p", "{output}"]

    def _run(self, command: list[str]) -> dict:
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "media.render"),
            "real ffmpeg render",
        )
        workers = WorkerRegistry()
        store = self.store
        workers.register(
            "media.render",
            CommandMediaWorker(command, store, output_name="master_video",
                               artifact_type="video",
                               producer="ffmpeg-fixture"),
            version="ffmpeg-fixture-v1",
        )

        def visual_witness(evidence: dict) -> dict:
            descriptor = evidence["final_artifacts"]["master_video"]["value"]
            report = VisualMediaQAWorker(store)({"master_video": descriptor})
            return report["visual_qa"]

        visual_witness.check_name = "independent-pixel-witness"
        intent = {
            "intent_id": "movie-real-001",
            "objective": "Render a master and prove it is alive",
            "required_outputs": ["master_video"],
        }
        return execute_intent(intent, catalog, workers,
                              independent_checks=[visual_witness])

    def setUp(self) -> None:
        self._tmp_ctx = tempfile.TemporaryDirectory()
        self.store = BinaryArtifactStore(Path(self._tmp_ctx.name) / "binary")

    def tearDown(self) -> None:
        self._tmp_ctx.cleanup()

    def test_alive_master_passes_the_independent_witness(self):
        result = self._run(self.RENDER_PASS)
        self.assertEqual(result["status"], "ACCEPTED", result["blockers"])
        record = result["final_artifacts"]["master_video"]
        self.assertEqual(record["value"]["schema"], BINARY_SCHEMA)
        self.assertTrue(self.store.verify(record["value"]))

    def test_black_master_is_rejected_by_the_independent_witness(self):
        """The runtime chain accepts the render; the pixel witness sees a dead
        picture and the envelope is REJECTED — acceptance is not promotion."""
        result = self._run(self.RENDER_BLACK)
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["final_artifacts"], {})
        kinds = [b["kind"] for b in result["blockers"]]
        self.assertIn("independent_check_failed", kinds)
        failure = result["blockers"][0]["failures"][0]
        self.assertEqual(failure["check"], "independent-pixel-witness")
        self.assertEqual(failure["verdict"]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
