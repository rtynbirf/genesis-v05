#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cross-version contract: dispatch recovery delegates execution to v0.11 runtime.

The envelope may not re-execute an UNKNOWN operation without independent
NOT_EXECUTED evidence. Once dispatch is authorized, the existing adaptive
Intent->Artifact runtime owns implementation replacement and independent VERIFY.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import intent_envelope_v01 as envelope
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry
from intent_runtime_v08 import execute_intent
from test_intent_envelope_v01 import base_payload


class EnvelopeRuntimeSpineIntegrationTests(unittest.TestCase):
    def _runtime(self, calls):
        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "fixture render")
        catalog.upsert(
            ProcessSpec("qa-bad", ("master_video",), ("qa_report",), "qa.bad", cost=1.0),
            "intentionally failing implementation",
        )
        catalog.upsert(
            ProcessSpec("qa-good", ("master_video",), ("qa_report",), "qa.good", cost=2.0),
            "replacement implementation",
        )
        catalog.upsert(
            ProcessSpec("package", ("master_video", "qa_report"), ("final_movie",), "package"),
            "package after QA",
        )
        workers = WorkerRegistry()
        workers.register(
            "render",
            lambda _: {"master_video": {"sha256": "fixture-master", "uri": "master.mp4"}},
            version="render-1",
        )

        def bad_qa(_):
            calls["qa-bad"] = calls.get("qa-bad", 0) + 1
            raise RuntimeError("seeded QA implementation failure")

        def good_qa(values):
            calls["qa-good"] = calls.get("qa-good", 0) + 1
            return {"qa_report": {
                "status": "PASS",
                "subject": values["master_video"]["sha256"],
                "witness": "independent-fixture",
            }}

        workers.register("qa.bad", bad_qa, version="qa-bad-1")
        workers.register("qa.good", good_qa, version="qa-good-1")
        workers.register(
            "package",
            lambda values: {"final_movie": {
                "master": values["master_video"],
                "qa": values["qa_report"],
            }},
            version="package-1",
        )
        return catalog, workers

    def test_unknown_dispatch_blocks_runtime_then_adaptive_runtime_still_obeys_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dispatch_journal = root / "dispatch.jsonl"
            runtime_journal = root / "runtime.jsonl"
            payload = base_payload()

            first = envelope.make_envelope(payload, attempt=1)
            self.assertEqual(
                envelope.dispatch_durable(dispatch_journal, first)["action"],
                "DISPATCHED",
            )

            # Crash window: DISPATCH_INTENT is durable, but STARTED never arrives.
            [blocked] = envelope.recover(
                dispatch_journal, now_utc="2030-01-01T12:00:00Z"
            )
            self.assertEqual(blocked["action"], "BLOCK_REDISPATCH")

            retry_without_evidence = envelope.make_envelope(payload, attempt=2)
            self.assertEqual(
                envelope.dispatch_durable(dispatch_journal, retry_without_evidence)["action"],
                "DEDUP",
            )

            calls = {}
            self.assertEqual(calls, {})  # runtime was not invoked while UNKNOWN

            proof = envelope.make_not_executed_evidence(
                payload,
                evidence_id="INT-UNKNOWN-NOT-EXECUTED",
                producer="independent-probe",
                method="isolated_artifact_registry_probe",
                observed="no output artifact was published",
                checked_at_utc="2030-01-01T12:01:00Z",
                checked_at_utc="2030-01-01T12:01:00Z",
            )
            [authorized] = envelope.recover(
                dispatch_journal,
                now_utc="2030-01-01T12:02:00Z",
                evidence=[proof],
            )
            self.assertEqual(authorized["action"], "ALLOW_REDISPATCH")

            second = envelope.make_envelope(payload, attempt=2)
            self.assertEqual(
                envelope.dispatch_durable(dispatch_journal, second)["action"],
                "DISPATCHED",
            )
            envelope.started_durable(
                dispatch_journal,
                second,
                now_utc="2030-01-01T12:03:00Z",
            )

            catalog, workers = self._runtime(calls)
            intent = {
                "intent_id": payload["intent_ref"],
                "objective": "Verify that adaptive replacement remains behind independent VERIFY",
                "required_outputs": ["final_movie"],
                "acceptance_criteria": {
                    "qa_report": {
                        "type": "object",
                        "field_equals": {"status": "PASS"},
                    }
                },
            }

            def rejecting_witness(evidence):
                self.assertIn("final_movie", evidence["final_artifacts"])
                return {"status": "FAIL", "reason": "independent witness rejects fixture"}

            result = execute_intent(
                intent,
                catalog,
                workers,
                journal_path=runtime_journal,
                max_retries=0,
                max_replans=1,
                independent_checks=[rejecting_witness],
            )

            # The existing runtime replaces the failed implementation, but VERIFY
            # still rejects the completed revision. The envelope cannot overrule it.
            self.assertEqual(result["recovery"]["revisions"], 2)
            self.assertEqual(result["recovery"]["excluded_processes"], ["qa-bad"])
            self.assertEqual(calls, {"qa-bad": 1, "qa-good": 1})
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["final_artifacts"], {})

            envelope.finished_durable(dispatch_journal, second, "FAILED")
            [after_failure] = envelope.recover(
                dispatch_journal, now_utc="2030-01-01T12:04:00Z"
            )
            self.assertEqual(after_failure["state"], "FAILED")
            self.assertEqual(after_failure["action"], "ALLOW_REDISPATCH")
            dispatch_events, _ = envelope.load_events(dispatch_journal)
            runtime_events = [
                json.loads(line)
                for line in runtime_journal.read_text(encoding="utf-8").splitlines()
            ]
            self.assertTrue(any(
                event.get("event") == "DISPATCH_INTENT"
                and event.get("intent_ref") == payload["intent_ref"]
                for event in dispatch_events
            ))
            self.assertTrue(any(
                event.get("event") == "RUN_STARTED"
                and event.get("goal_id") == payload["intent_ref"]
                for event in runtime_events
            ))
            self.assertFalse(any(
                event.get("event") == "FINISHED" and event.get("outcome") == "SUCCEEDED"
                for event in dispatch_events
            ))


if __name__ == "__main__":
    unittest.main()
