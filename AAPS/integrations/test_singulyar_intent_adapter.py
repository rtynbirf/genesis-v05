import copy
import unittest

try:
    from .singulyar_intent_adapter import (
        SingulyarAdapterError,
        approval_requirement_for,
        build_review_intent,
        record_review_decision,
    )
except ImportError:  # direct execution from AAPS/integrations
    from singulyar_intent_adapter import (
        SingulyarAdapterError,
        approval_requirement_for,
        build_review_intent,
        record_review_decision,
    )


def request():
    return build_review_intent(
        intent_id="review-001", artifact_id="EP003-STORYBOARD",
        artifact_ref="GENESIS/production/apo-chemu/EPISODE_003_STORYBOARD.md@abc123",
        requested_action="approve_storyboard", reviewer_id="human:director-01",
        rationale="Review shot continuity and staging.",
    )


class SingulyarIntentAdapterTests(unittest.TestCase):
    def test_pending_request_has_no_transport_or_release_authority(self):
        r = request()
        self.assertEqual(r["review"]["status"], "PENDING")
        self.assertEqual(r["envelope"]["состояние"], "не готово")
        self.assertFalse(r["transport"]["consent"])
        self.assertFalse(r["transport"]["sent"])
        self.assertFalse(r["release_authority"])
        self.assertEqual(
            approval_requirement_for(r),
            "singulyar-review:" + r["binding_sha256"],
        )

    def test_approval_declaration_never_emits_genesis_approval_evidence(self):
        original = request()
        required = approval_requirement_for(original)
        r = record_review_decision(
            original, decision="APPROVED", reviewer_id="human:director-01",
            decided_at="2026-12-18T12:00:00+03:00",
            evidence_refs=["review://director-01/decision-001"],
        )
        self.assertEqual(r["review"]["status"], "UNAUTHENTICATED_DECLARATION")
        self.assertEqual(r["review"]["decision"], "APPROVED")
        self.assertEqual(r["review"]["assurance"], "UNAUTHENTICATED_REVIEWER_DECLARATION")
        self.assertFalse(r["review"]["reviewer_identity_authenticated"])
        self.assertTrue(r["review"]["approval_requires_trusted_attestation"])
        self.assertEqual(r["review"]["approval_evidence"], [])
        self.assertEqual(r["envelope"]["состояние"], "не подтверждено")
        self.assertEqual(required, "singulyar-review:" + original["binding_sha256"])
        self.assertFalse(r["transport"]["consent"])
        self.assertFalse(r["transport"]["sent"])
        self.assertFalse(r["release_authority"])
        self.assertEqual(original["review"]["status"], "PENDING")

    def test_spoofed_assigned_reviewer_label_still_cannot_authorize(self):
        r = record_review_decision(
            request(), decision="APPROVED", reviewer_id="human:director-01",
            decided_at="2026-12-18T12:00:00Z",
        )
        self.assertEqual(r["review"]["decision"], "APPROVED")
        self.assertEqual(r["review"]["approval_evidence"], [])
        self.assertEqual(r["policy"]["reviewer_identity_authenticated"], False)
        self.assertTrue(r["policy"]["approval_requires_trusted_attestation"])

    def test_rejection_never_emits_approval_evidence(self):
        r = record_review_decision(
            request(), decision="REJECTED", reviewer_id="human:director-01",
            decided_at="2026-12-18T12:00:00Z",
        )
        self.assertEqual(r["envelope"]["состояние"], "отказано")
        self.assertTrue(r["envelope"]["причина"])
        self.assertEqual(r["review"]["approval_evidence"], [])

    def test_binding_changes_when_artifact_or_action_changes(self):
        first = request()
        other = build_review_intent(
            intent_id="review-001", artifact_id="OTHER",
            artifact_ref="GENESIS/other@abc", requested_action="approve_storyboard",
            reviewer_id="human:director-01", rationale="Review shot continuity and staging.",
        )
        self.assertNotEqual(
            approval_requirement_for(first), approval_requirement_for(other)
        )

    def test_tampered_request_rejected_before_decision(self):
        tampered = copy.deepcopy(request())
        tampered["envelope"]["вход"]["artifact_ref"] += "#changed"
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                tampered, decision="APPROVED", reviewer_id="human:director-01",
                decided_at="2026-12-18T12:00:00Z",
            )

    def test_tampered_assigned_reviewer_rejected(self):
        tampered = copy.deepcopy(request())
        tampered["review"]["reviewer_id"] = "agent:attacker"
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                tampered, decision="APPROVED", reviewer_id="agent:attacker",
                decided_at="2026-12-18T12:00:00Z",
            )

    def test_wrong_reviewer_rejected(self):
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                request(), decision="APPROVED", reviewer_id="agent:other",
                decided_at="2026-12-18T12:00:00Z",
            )

    def test_unknown_decision_rejected(self):
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                request(), decision="MAYBE", reviewer_id="human:director-01",
                decided_at="2026-12-18T12:00:00Z",
            )

    def test_non_string_decisions_rejected_with_adapter_error(self):
        for decision in (None, 1, [], {}):
            with self.subTest(decision=decision):
                with self.assertRaises(SingulyarAdapterError):
                    record_review_decision(
                        request(), decision=decision, reviewer_id="human:director-01",
                        decided_at="2026-12-18T12:00:00Z",
                    )

    def test_second_decision_rejected(self):
        first = record_review_decision(
            request(), decision="APPROVED", reviewer_id="human:director-01",
            decided_at="2026-12-18T12:00:00Z",
        )
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                first, decision="REJECTED", reviewer_id="human:director-01",
                decided_at="2026-12-18T12:01:00Z",
            )

    def test_naive_timestamp_rejected(self):
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                request(), decision="APPROVED", reviewer_id="human:director-01",
                decided_at="2026-12-18T12:00:00",
            )

    def test_duplicate_evidence_refs_rejected(self):
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(
                request(), decision="APPROVED", reviewer_id="human:director-01",
                decided_at="2026-12-18T12:00:00Z", evidence_refs=["x", "x"],
            )

    def test_required_fields_enforced(self):
        with self.assertRaises(SingulyarAdapterError):
            build_review_intent(
                intent_id="", artifact_id="x", artifact_ref="x",
                requested_action="x", reviewer_id="x", rationale="x",
            )


class SingulyarGenesisApprovalIntegrationTests(unittest.TestCase):
    def _run(self, approved: bool):
        from intent_runtime_v08 import execute_intent
        from planner_v06 import ProcessCatalog, ProcessSpec
        from runtime_v06 import WorkerRegistry

        review_request = request()
        binding = review_request["envelope"]["вход"]
        artifact_id = binding["artifact_id"]
        artifact_ref = binding["artifact_ref"]
        required = approval_requirement_for(review_request)
        if approved:
            review_request = record_review_decision(
                review_request, decision="APPROVED",
                reviewer_id="human:director-01",
                decided_at="2026-12-28T12:00:00+03:00",
                evidence_refs=["review://director-01/decision-002"],
            )

        calls = []
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("review-action", (artifact_id,), ("review_receipt",), "review"),
            "synthetic approval integration test",
        )
        workers = WorkerRegistry()
        def review_action(inputs):
            calls.append("review-action")
            return {"review_receipt": {
                "artifact_id": artifact_id,
                "artifact_ref": artifact_ref,
                "source": inputs[artifact_id],
            }}
        workers.register("review", review_action, version="approval-integration-test-2")

        result = execute_intent(
            {
                "intent_id": review_request["envelope"]["ид"],
                "objective": review_request["envelope"]["намерение"],
                "required_outputs": ["review_receipt"],
                "constraints": {"initial_artifacts": [artifact_id]},
                "required_approvals": [required],
            },
            catalog,
            workers,
            initial_artifacts={artifact_id: {"ref": artifact_ref, "sha256": "fixture-digest"}},
            # Adversarially submit the publicly reproducible binding token anyway.
            # A local declaration plus a caller-supplied token must still be blocked.
            approval_evidence={required} if approved else set(),
            max_retries=0,
        )
        return result, calls

    def test_pending_review_blocks_genesis_before_worker_execution(self):
        result, calls = self._run(approved=False)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(calls, [])
        self.assertEqual(result["final_artifacts"], {})
        self.assertIn("missing_approvals", {item["kind"] for item in result["blockers"]})

    def test_local_approval_declaration_and_forged_token_do_not_authorize_worker(self):
        result, calls = self._run(approved=True)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(calls, [])
        self.assertEqual(result["final_artifacts"], {})
        self.assertIn("missing_approvals", {item["kind"] for item in result["blockers"]})

    def test_approval_for_another_artifact_does_not_authorize_this_intent(self):
        from intent_runtime_v08 import execute_intent
        from planner_v06 import ProcessCatalog, ProcessSpec
        from runtime_v06 import WorkerRegistry

        approved = record_review_decision(
            request(), decision="APPROVED", reviewer_id="human:director-01",
            decided_at="2026-12-28T12:00:00+03:00",
        )
        other_request = build_review_intent(
            intent_id="review-other", artifact_id="OTHER-ARTIFACT",
            artifact_ref="GENESIS/other@different-digest",
            requested_action="approve_storyboard",
            reviewer_id="human:director-01", rationale="Different artifact.",
        )
        other_binding = other_request["envelope"]["вход"]
        other_requirement = approval_requirement_for(other_request)
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("review-action", (other_binding["artifact_id"],), ("review_receipt",), "review"),
            "synthetic mismatch test",
        )
        workers = WorkerRegistry()
        calls = []
        workers.register(
            "review", lambda _: calls.append("review-action") or {"review_receipt": "receipt"},
            version="approval-integration-test-2",
        )
        result = execute_intent(
            {
                "intent_id": other_request["envelope"]["ид"],
                "objective": other_request["envelope"]["намерение"],
                "required_outputs": ["review_receipt"],
                "constraints": {"initial_artifacts": [other_binding["artifact_id"]]},
                "required_approvals": [other_requirement],
            },
            catalog, workers,
            initial_artifacts={other_binding["artifact_id"]: {"ref": other_binding["artifact_ref"]}},
            approval_evidence=set(approved["review"]["approval_evidence"]),
            max_retries=0,
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(calls, [])
        self.assertIn("missing_approvals", {item["kind"] for item in result["blockers"]})


if __name__ == "__main__":
    unittest.main()
