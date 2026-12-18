import unittest

from singulyar_intent_adapter import SingulyarAdapterError, build_review_intent, record_review_decision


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

    def test_approval_is_not_transport_or_release(self):
        original = request()
        r = record_review_decision(original, decision="APPROVED",
            reviewer_id="human:director-01", decided_at="2026-12-18T12:00:00+03:00",
            evidence_refs=["review://director-01/decision-001"])
        self.assertEqual(r["review"]["status"], "APPROVED")
        self.assertEqual(r["envelope"]["состояние"], "готово")
        self.assertFalse(r["transport"]["consent"])
        self.assertFalse(r["transport"]["sent"])
        self.assertFalse(r["release_authority"])
        self.assertEqual(original["review"]["status"], "PENDING")

    def test_rejection_has_reason(self):
        r = record_review_decision(request(), decision="REJECTED",
            reviewer_id="human:director-01", decided_at="2026-12-18T12:00:00Z")
        self.assertEqual(r["envelope"]["состояние"], "отказано")
        self.assertTrue(r["envelope"]["причина"])

    def test_wrong_reviewer_rejected(self):
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(request(), decision="APPROVED",
                reviewer_id="agent:other", decided_at="2026-12-18T12:00:00Z")

    def test_unknown_decision_rejected(self):
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(request(), decision="MAYBE",
                reviewer_id="human:director-01", decided_at="2026-12-18T12:00:00Z")

    def test_second_decision_rejected(self):
        first = record_review_decision(request(), decision="APPROVED",
            reviewer_id="human:director-01", decided_at="2026-12-18T12:00:00Z")
        with self.assertRaises(SingulyarAdapterError):
            record_review_decision(first, decision="REJECTED",
                reviewer_id="human:director-01", decided_at="2026-12-18T12:01:00Z")

    def test_required_fields_enforced(self):
        with self.assertRaises(SingulyarAdapterError):
            build_review_intent(intent_id="", artifact_id="x", artifact_ref="x",
                requested_action="x", reviewer_id="x", rationale="x")


if __name__ == "__main__":
    unittest.main()
