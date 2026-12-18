import unittest

from AAPS.integrations.singulyar.human_review_adapter import (
    MappingError,
    map_review_event,
)


VALID_EVENT = {
    "schema": "aaps.review-event.v0.1",
    "event_id": "review-0001",
    "created_at": "2026-12-18T10:30:00+03:00",
    "sender": "aaps://review-service",
    "recipient": "human://reviewer-42",
    "title": "Gate review required",
    "summary": "Please review the evidence and record a decision.",
    "review_state": "BLOCKED",
    "source_ref": "genesis://pipeline/episode-001",
    "evidence_refs": ["github://repo/blob/abc123/evidence.md"],
}


class SingulyarHumanReviewAdapterTests(unittest.TestCase):
    def test_maps_to_singulyar_draft(self):
        result = map_review_event(VALID_EVENT)
        self.assertEqual(result["schema"], "singulyar.object.v0.1")
        self.assertEqual(result["kind"], "text")
        self.assertEqual(result["delivery"]["state"], "draft")
        self.assertEqual(result["createdAt"], "2026-12-18T07:30:00Z")
        self.assertEqual(result["payload"]["aaps_review"]["review_state"], "BLOCKED")

    def test_does_not_create_or_assume_consent(self):
        result = map_review_event(VALID_EVENT)
        self.assertNotIn("consent", result)
        self.assertEqual(
            result["payload"]["aaps_review"]["approval_semantics"],
            "observation_only_human_decision_not_implied",
        )

    def test_does_not_equate_pass_with_approval(self):
        event = dict(VALID_EVENT, review_state="PASS")
        result = map_review_event(event)
        self.assertEqual(result["payload"]["aaps_review"]["review_state"], "PASS")
        self.assertNotIn("human_approval", result["payload"]["aaps_review"])

    def test_rejects_unknown_schema(self):
        with self.assertRaisesRegex(MappingError, "unsupported"):
            map_review_event(dict(VALID_EVENT, schema="aaps.review-event.v9"))

    def test_rejects_missing_recipient(self):
        event = dict(VALID_EVENT)
        del event["recipient"]
        with self.assertRaisesRegex(MappingError, "recipient"):
            map_review_event(event)

    def test_rejects_timezone_naive_timestamp(self):
        with self.assertRaisesRegex(MappingError, "timezone"):
            map_review_event(dict(VALID_EVENT, created_at="2026-12-18T10:30:00"))

    def test_rejects_invalid_review_state(self):
        with self.assertRaisesRegex(MappingError, "review_state"):
            map_review_event(dict(VALID_EVENT, review_state="APPROVED"))

    def test_rejects_malformed_evidence(self):
        with self.assertRaisesRegex(MappingError, "evidence_refs"):
            map_review_event(dict(VALID_EVENT, evidence_refs=[""]))

    def test_is_deterministic_for_same_event(self):
        self.assertEqual(map_review_event(VALID_EVENT), map_review_event(VALID_EVENT))


if __name__ == "__main__":
    unittest.main()
