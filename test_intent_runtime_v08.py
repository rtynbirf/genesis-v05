#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end tests for GENESIS v0.8 Intent -> accepted artifact boundary."""
import tempfile
import unittest
from pathlib import Path

from intent_runtime_v08 import execute_intent
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, WorkerRegistry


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


if __name__ == "__main__":
    unittest.main()
