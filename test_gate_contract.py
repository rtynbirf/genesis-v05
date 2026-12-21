#!/usr/bin/env python3
"""Phase B tests: gate decision contracts over the Intent -> Artifact spine.

B1 — gate.decision schema: at timestamp, 64-hex evidence hashes, registry-aware
     rules (gate exists, decision allowed, APPROVED requires gate evidence).
B2 — required-gate enforcement: a registry process cannot run until every gate
     guarding its transitive upstream holds a valid APPROVED decision artifact;
     a plan that omits the gate task is fail-closed, not silently accepted.
B3 — rework path: a non-APPROVED gate decision is never restored as final on
     resume; the rework run re-executes the gate and dependents unblock.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from intent_runtime import IntentRuntime, builtin_handlers
from process_registry import (
    ProcessRegistry,
    RegistryError,
    default_core_path,
    make_gate_decision,
    validate_gate_decision,
)

FULL_CONTOUR = ["DEV.charter", "DEV.story", "PRE.storyboard", "PRE.animatic",
                "POST.master", "QC.report"]


def load_registry() -> ProcessRegistry:
    return ProcessRegistry.load(default_core_path())


def intent_from_skeleton(skeleton: dict) -> dict:
    return skeleton


class GateDecisionSchemaTests(unittest.TestCase):
    """B1: the record schema is fail-closed."""

    def test_make_gate_decision_carries_iso_timestamp(self):
        record = make_gate_decision("G01", "APPROVED",
                                    evidence_hashes={"project_charter": "a" * 64},
                                    decided_by="qa")
        self.assertEqual(record["kind"], "gate.decision")
        self.assertIn("at", record)
        validate_gate_decision(record)  # structural rules pass

    def test_structural_rejects_missing_at(self):
        record = make_gate_decision("G01", "REJECTED")
        del record["at"]
        with self.assertRaisesRegex(RegistryError, "at must be"):
            validate_gate_decision(record)

    def test_structural_rejects_bad_at_and_bad_hash(self):
        record = make_gate_decision("G01", "REJECTED", at="not-a-date")
        with self.assertRaisesRegex(RegistryError, "parseable ISO-8601"):
            validate_gate_decision(record)
        record = make_gate_decision("G01", "APPROVED",
                                    evidence_hashes={"x": "zzz-not-hex"})
        with self.assertRaisesRegex(RegistryError, "64-hex sha256"):
            validate_gate_decision(record)

    def test_structural_rejects_wrong_kind_and_empty_decided_by(self):
        record = make_gate_decision("G01", "REJECTED")
        record["kind"] = "something.else"
        with self.assertRaisesRegex(RegistryError, "kind"):
            validate_gate_decision(record)
        record = make_gate_decision("G01", "REJECTED", decided_by="  ")
        with self.assertRaisesRegex(RegistryError, "decided_by"):
            validate_gate_decision(record)

    def test_registry_aware_rules(self):
        registry = load_registry()
        # unknown gate id
        record = make_gate_decision("G99", "APPROVED")
        with self.assertRaisesRegex(RegistryError, "unknown gate: G99"):
            validate_gate_decision(record, registry)
        # decision not allowed for the gate (record built directly to reach
        # the registry check: make_gate_decision validates GATE_DECISIONS first)
        record = {"kind": "gate.decision", "gate_id": "G01", "decision": "HOLD",
                  "evidence_hashes": {}, "decided_by": "qa", "at": "2026-12-21T00:00:00+00:00"}
        with self.assertRaisesRegex(RegistryError, "not allowed for gate G01"):
            validate_gate_decision(record, registry)
        # APPROVED without the gate's declared evidence names
        record = make_gate_decision("G01", "APPROVED")
        with self.assertRaisesRegex(RegistryError, "APPROVED requires evidence"):
            validate_gate_decision(record, registry)
        # APPROVED with the declared evidence passes registry-aware validation
        record = make_gate_decision(
            "G01", "APPROVED", evidence_hashes={"project_charter": "b" * 64}
        )
        self.assertEqual(validate_gate_decision(record, registry), record)
        # REJECTED is allowed without evidence
        record = make_gate_decision("G01", "REJECTED")
        validate_gate_decision(record, registry)

    def test_gate_decide_output_passes_full_validation(self):
        handlers = builtin_handlers()
        payload = {
            "schema": "genesis.intent.v1",
            "intent_id": "b1-integration",
            "objective": "gate record passes schema",
            "required_outputs": ["GATE.G01"],
            "tasks": [
                {"task_id": "DEV.charter", "capability": "core.charter",
                 "inputs": {"title": "Charter", "objective": "o", "audience": "a",
                            "format": "f"}},
                {"task_id": "GATE.G01", "capability": "core.gate_decide",
                 "depends_on": ["DEV.charter"],
                 "inputs": {"gate_id": "G01", "decision": "APPROVED",
                            "evidence_map": {"project_charter": "DEV.charter"},
                            "required_evidence": ["project_charter"]},
                 "output_type": "gate.decision",
                 "acceptance": {"type": "object",
                                "required_keys": ["kind", "gate_id", "decision",
                                                  "evidence_hashes", "at"]}},
            ],
        }
        runtime = IntentRuntime(handlers)
        run = runtime.execute(runtime.from_intent(payload))
        self.assertEqual(run.verdict, "PASS")
        validate_gate_decision(run.artifacts["GATE.G01"].content, load_registry())


class RequiredGateEnforcementTests(unittest.TestCase):
    """B2: gate tasks cannot be skipped; records must be valid; guards derive
    from the plan, so joint phase gates never deadlock their own processes."""

    def test_plan_omitting_gate_task_is_fail_closed(self):
        registry = load_registry()
        skeleton = registry.intent_skeleton(["DEV.charter", "DEV.story"])
        runtime = IntentRuntime(builtin_handlers(), gate_registry=registry)
        run = runtime.execute(runtime.from_intent(skeleton))
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertEqual(run.tasks["DEV.charter"].status, "ACCEPTED")
        self.assertEqual(run.tasks["DEV.story"].status, "BLOCKED")
        reasons = {
            e.get("reason"): e.get("gate_id")
            for e in run.events if e["kind"] == "TASK_BLOCKED"
        }
        self.assertEqual(reasons.get("required_gate_missing"), "G01")

    def test_gated_contour_passes_end_to_end(self):
        registry = load_registry()
        skeleton = registry.intent_skeleton_with_gates(FULL_CONTOUR)
        runtime = IntentRuntime(builtin_handlers(), artifact_store=None,
                                gate_registry=registry)
        run = runtime.execute(runtime.from_intent(skeleton))
        self.assertEqual(run.verdict, "PASS", run.tasks)
        self.assertTrue(all(
            task.status == "ACCEPTED" for task in run.tasks.values()
        ))
        gate_ids = sorted(tid for tid in run.tasks if tid.startswith("GATE."))
        self.assertEqual(gate_ids, ["GATE.G01", "GATE.G02", "GATE.G05",
                                    "GATE.G13", "GATE.G14"])
        self.assertEqual(run.required_outputs, ("GATE.G14",))
        # the final gate carries evidence hashes for the QC report
        g14 = run.artifacts["GATE.G14"].content
        self.assertEqual(g14["evidence_hashes"]["qc_report"],
                         run.artifacts["QC.report"].content_hash)

    def test_joint_phase_gate_does_not_deadlock_own_processes(self):
        registry = load_registry()
        skeleton = registry.intent_skeleton_with_gates(
            ["DEV.charter", "DEV.story", "PRE.storyboard", "PRE.animatic"]
        )
        runtime = IntentRuntime(builtin_handlers(), gate_registry=registry)
        run = runtime.execute(runtime.from_intent(skeleton))
        # PRE.animatic itself must run: G05 guards the phase, not its own inputs
        self.assertEqual(run.tasks["PRE.animatic"].status, "ACCEPTED")
        self.assertEqual(run.tasks["GATE.G05"].status, "ACCEPTED")
        self.assertEqual(run.verdict, "PASS")

    def test_malformed_gate_record_blocks_consumers(self):
        registry = load_registry()
        payload = {
            "schema": "genesis.intent.v1",
            "intent_id": "b2-invalid-record",
            "objective": "invalid APPROVED record must not unlock consumers",
            "required_outputs": ["DEV.story"],
            "tasks": [
                {"task_id": "DEV.charter", "capability": "core.charter",
                 "inputs": {"title": "Charter"}},
                {"task_id": "GATE.G01", "capability": "core.emit",
                 "depends_on": ["DEV.charter"],
                 "inputs": {"value": {"kind": "gate.decision", "gate_id": "G01",
                                      "decision": "APPROVED",
                                      "evidence_hashes": {},
                                      "decided_by": "cheat"}},
                 "output_type": "gate.decision",
                 "acceptance": {"type": "object",
                                "required_keys": ["kind", "gate_id", "decision"]}},
                {"task_id": "DEV.story", "capability": "core.story",
                 "depends_on": ["DEV.charter", "GATE.G01"],
                 "inputs": {"logline": "L", "beats": ["b1"]}},
            ],
        }
        runtime = IntentRuntime(builtin_handlers(), gate_registry=registry)
        run = runtime.execute(runtime.from_intent(payload))
        self.assertEqual(run.tasks["GATE.G01"].status, "ACCEPTED",
                         "the producer of a malformed record is a normal task")
        self.assertEqual(run.tasks["DEV.story"].status, "BLOCKED")
        reasons = {
            e.get("reason"): e.get("gate_id")
            for e in run.events if e["kind"] == "TASK_BLOCKED"
        }
        self.assertEqual(reasons.get("gate_record_invalid"), "G01")
        self.assertEqual(run.verdict, "PARTIAL")


class GateReworkTests(unittest.TestCase):
    """B3: NEEDS_REVISION blocks dependents now and re-runs after rework."""

    def _gated_skeleton(self, decisions: dict[str, str]) -> dict:
        registry = load_registry()
        return registry.intent_skeleton_with_gates(
            ["DEV.charter", "DEV.story"], decisions=decisions
        )

    def test_needs_revision_blocks_dependents_until_rework_run(self):
        registry = load_registry()
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            journal = Path(tmp) / "journal.jsonl"

            # Run 1: G01 returns NEEDS_REVISION -> story blocked, final gate missing.
            first_intent = self._gated_skeleton({"G01": "NEEDS_REVISION"})
            runtime = IntentRuntime(builtin_handlers(), artifact_store=store,
                                    journal_path=journal, gate_registry=registry)
            run1 = runtime.execute(runtime.from_intent(first_intent))
            self.assertEqual(run1.verdict, "PARTIAL")
            self.assertEqual(run1.tasks["GATE.G01"].status, "ACCEPTED")
            self.assertEqual(run1.tasks["DEV.story"].status, "BLOCKED")
            self.assertEqual(
                run1.artifacts["GATE.G01"].content["decision"], "NEEDS_REVISION"
            )

            # Run 2 (rework): corrected decision in the intent; resume must NOT
            # restore the NEEDS_REVISION record as final — the gate re-executes.
            rework_intent = self._gated_skeleton({})
            runtime2 = IntentRuntime(builtin_handlers(), artifact_store=store,
                                     journal_path=journal, gate_registry=registry)
            run2 = runtime2.execute(runtime2.from_intent(rework_intent), resume=True)
            kinds = [e["kind"] for e in run2.events]
            self.assertIn("TASK_REWORK_REQUIRED", kinds)
            self.assertEqual(run2.verdict, "PASS", run2.tasks)
            self.assertEqual(run2.tasks["GATE.G01"].status, "ACCEPTED")
            self.assertEqual(
                run2.artifacts["GATE.G01"].content["decision"], "APPROVED"
            )
            self.assertEqual(run2.tasks["DEV.story"].status, "ACCEPTED")
            self.assertGreater(run2.tasks["GATE.G01"].attempts, 0)
            # upstream charter was resumed, not recomputed
            self.assertIn("TASK_RESUMED", kinds)
            # evidence in the new decision binds to the resumed charter hash
            self.assertEqual(
                run2.artifacts["GATE.G01"].content["evidence_hashes"]["project_charter"],
                run2.artifacts["DEV.charter"].content_hash,
            )

    def test_rejected_gate_record_never_unblocks_after_resume(self):
        registry = load_registry()
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            rejected = self._gated_skeleton({"G01": "REJECTED"})
            runtime = IntentRuntime(builtin_handlers(), artifact_store=store,
                                    gate_registry=registry)
            run1 = runtime.execute(runtime.from_intent(rejected))
            self.assertEqual(run1.verdict, "PARTIAL")
            # Same intent again, no correction: gate re-runs, is REJECTED again,
            # story stays blocked — rework loop cannot be bypassed by resuming.
            run2 = runtime.execute(runtime.from_intent(rejected), resume=True)
            self.assertEqual(run2.tasks["DEV.story"].status, "BLOCKED")
            self.assertEqual(run2.verdict, "PARTIAL")


class RegistrySkeletonTests(unittest.TestCase):
    def test_gated_skeleton_is_valid_intent_and_deterministic(self):
        registry = load_registry()
        skeleton = registry.intent_skeleton_with_gates(FULL_CONTOUR)
        run = IntentRuntime.from_intent(skeleton)  # validates schema + DAG
        self.assertEqual(len(run.tasks), 11)
        again = registry.intent_skeleton_with_gates(FULL_CONTOUR)
        self.assertEqual(json.dumps(skeleton, sort_keys=True),
                         json.dumps(again, sort_keys=True))
        # downstream tasks explicitly wait for their phase gates
        self.assertIn("GATE.G01", run.tasks["DEV.story"].depends_on)
        self.assertIn("GATE.G02", run.tasks["PRE.storyboard"].depends_on)
        self.assertIn("GATE.G05", run.tasks["POST.master"].depends_on)
        self.assertIn("GATE.G13", run.tasks["QC.report"].depends_on)
        # G05 does not deadlock PRE.animatic (joint phase gate)
        self.assertNotIn("GATE.G05", run.tasks["PRE.animatic"].depends_on)

    def test_gated_skeleton_follows_the_plan_not_the_whole_registry(self):
        registry = load_registry()
        # A development subplan carries only the gates its processes declare.
        skeleton = registry.intent_skeleton_with_gates(["DEV.charter", "DEV.story"])
        run = IntentRuntime.from_intent(skeleton)
        gate_tasks = sorted(tid for tid in run.tasks if tid.startswith("GATE."))
        self.assertEqual(gate_tasks, ["GATE.G01", "GATE.G02"])
        self.assertEqual(run.required_outputs, ("GATE.G02",))
        # validate_plan still guards upstream closure: a lone downstream process
        # cannot be planned in isolation.
        with self.assertRaisesRegex(RegistryError, "missing dependencies"):
            registry.intent_skeleton_with_gates(["PRE.animatic"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
