import importlib.util
import sys
import unittest
from pathlib import Path

P = Path(__file__).with_name("item_004_age_classifier.py")
S = importlib.util.spec_from_file_location("item004", P)
M = importlib.util.module_from_spec(S)
sys.modules[S.name] = M
S.loader.exec_module(M)

DIMENSIONS = ("violence", "fear", "language", "sexual_content", "substances",
              "dangerous_imitation", "complexity", "accessibility")
REVIEW = {key: "NONE" for key in DIMENSIONS}


class AgeTests(unittest.TestCase):
    def brief(self, **kw):
        result = {
            "age_group": {
                "minimum_age": 6, "maximum_age": 9, "label": "6–9",
                "rationale": "Content and comprehension review."
            },
            "content_suitability_review": dict(REVIEW),
        }
        result.update(kw)
        return result

    def control(self, **kw):
        result = {
            "evidence_refs": ["evidence://review/fear-01"],
            "mitigation": "Use indirect staging and remove threatening close-ups.",
            "residual_rating": "LOW",
            "reviewed_by": "qualified-reviewer",
            "reviewed_at": "2026-12-19T10:00:00+00:00",
        }
        result.update(kw)
        return result

    def test_complete_ready(self):
        self.assertEqual(M.classify(self.brief()).status, "READY_FOR_APPROVAL")

    def test_missing_group_needs_input(self):
        self.assertEqual(M.classify(self.brief(age_group=None)).status, "NEEDS_INPUT")

    def test_min_greater_than_max_rejected(self):
        with self.assertRaises(ValueError):
            M.classify(self.brief(age_group={"minimum_age": 10, "maximum_age": 5}))

    def test_bool_age_rejected(self):
        with self.assertRaises(ValueError):
            M.classify(self.brief(age_group={"minimum_age": True, "maximum_age": 9}))

    def test_unassessed_not_none(self):
        self.assertEqual(M.classify(self.brief(content_suitability_review={})).status, "NEEDS_INPUT")

    def test_moderate_requires_review(self):
        review = dict(REVIEW)
        review["fear"] = "MODERATE"
        self.assertEqual(M.classify(self.brief(content_suitability_review=review)).status, "NEEDS_REVIEW")

    def test_high_requires_review(self):
        review = dict(REVIEW)
        review["dangerous_imitation"] = "HIGH"
        self.assertEqual(M.classify(self.brief(content_suitability_review=review)).status, "NEEDS_REVIEW")

    def test_unknown_rating_rejected(self):
        review = dict(REVIEW)
        review["violence"] = "MAYBE"
        with self.assertRaises(ValueError):
            M.classify(self.brief(content_suitability_review=review))

    def test_unhashable_rating_rejected(self):
        review = dict(REVIEW)
        review["violence"] = []
        with self.assertRaises(ValueError):
            M.classify(self.brief(content_suitability_review=review))

    def test_non_string_rating_rejected(self):
        review = dict(REVIEW)
        review["fear"] = 1
        with self.assertRaises(ValueError):
            M.classify(self.brief(content_suitability_review=review))

    def test_moderate_with_complete_control_can_proceed_to_approval(self):
        review = dict(REVIEW)
        review["fear"] = "MODERATE"
        result = M.classify(self.brief(
            content_suitability_review=review,
            risk_controls={"fear": self.control()},
        ))
        self.assertEqual(result.status, "READY_FOR_APPROVAL")
        self.assertEqual(result.risk_controls["fear"]["residual_rating"], "LOW")

    def test_high_without_control_stays_under_review(self):
        review = dict(REVIEW)
        review["dangerous_imitation"] = "HIGH"
        result = M.classify(self.brief(content_suitability_review=review))
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertTrue(result.required_followups)

    def test_control_requires_evidence(self):
        review = dict(REVIEW)
        review["fear"] = "MODERATE"
        control = self.control(evidence_refs=[])
        result = M.classify(self.brief(
            content_suitability_review=review, risk_controls={"fear": control}
        ))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_control_requires_mitigation(self):
        review = dict(REVIEW)
        review["fear"] = "MODERATE"
        result = M.classify(self.brief(
            content_suitability_review=review,
            risk_controls={"fear": self.control(mitigation=" ")},
        ))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_control_requires_timezone_aware_review_timestamp(self):
        review = dict(REVIEW)
        review["fear"] = "MODERATE"
        result = M.classify(self.brief(
            content_suitability_review=review,
            risk_controls={"fear": self.control(reviewed_at="2026-12-19T10:00:00")},
        ))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_unexpected_risk_control_dimension_rejected_by_missing_required_control(self):
        review = dict(REVIEW)
        review["fear"] = "MODERATE"
        result = M.classify(self.brief(
            content_suitability_review=review,
            risk_controls={"violence": self.control()},
        ))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_valid_approval_locks(self):
        brief = self.brief()
        brief["decision"] = {
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T00:00:00Z",
        }
        self.assertEqual(M.classify(brief).status, "LOCKED")

    def test_malformed_approval_timestamp_does_not_lock(self):
        brief = self.brief()
        brief["decision"] = {
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "yesterday",
        }
        result = M.classify(brief)
        self.assertNotEqual(result.status, "LOCKED")
        self.assertIsNone(result.decision)

    def test_approval_timestamp_requires_timezone(self):
        brief = self.brief()
        brief["decision"] = {
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T00:00:00",
        }
        self.assertNotEqual(M.classify(brief).status, "LOCKED")

    def test_blank_approver_does_not_lock(self):
        brief = self.brief()
        brief["decision"] = {
            "status": "APPROVED", "approved_by": " ",
            "approved_at": "2026-12-19T00:00:00Z",
        }
        self.assertNotEqual(M.classify(brief).status, "LOCKED")


if __name__ == "__main__":
    unittest.main()
