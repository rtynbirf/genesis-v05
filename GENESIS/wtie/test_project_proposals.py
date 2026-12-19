"""Regression tests for the explicit, unapproved apo-chemu PPIE/ACIE proposals."""
import json
import unittest
from pathlib import Path

from purpose_engine import validate_purpose_charter
from audience_engine import validate_audience_profile

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "GENESIS" / "production" / "apo-chemu"


def load_json(name):
    return json.loads((PROJECT / name).read_text(encoding="utf-8"))


class TestProjectDecisionProposals(unittest.TestCase):
    def test_purpose_proposal_is_structurally_valid_but_not_approved(self):
        charter = load_json("PURPOSE_CHARTER_PROPOSAL.json")
        result = validate_purpose_charter(charter)
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertTrue(result["requires_human_approval"])
        self.assertEqual(charter["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertEqual(len(result["primary_objective_ids"]), 1)
        self.assertTrue(all(o["original_wording"].strip() for o in result["objectives"]))

    def test_purpose_proposal_preserves_qualitative_primary_goal(self):
        charter = load_json("PURPOSE_CHARTER_PROPOSAL.json")
        primary = next(o for o in charter["objectives"] if o["priority"] == "PRIMARY")
        self.assertEqual(primary["evidence_type"], "QUALITATIVE")
        self.assertIsNone(primary["baseline"])
        self.assertIsNone(primary["target"])
        self.assertIsNone(primary["time_window"])
        self.assertFalse(primary["claims_causation"])

    def test_audience_proposal_is_blocked_until_child_safeguards_are_authorized(self):
        profile = load_json("AUDIENCE_PROFILE_PROPOSAL.json")
        result = validate_audience_profile(profile)
        self.assertEqual(profile["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertEqual(profile["research_authorization"], "NOT_GRANTED")
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertTrue(any("guardian consent" in e for e in result["errors"]))
        self.assertTrue(result["requires_human_approval"])

    def test_audience_proposal_does_not_decide_age_or_platform(self):
        profile = load_json("AUDIENCE_PROFILE_PROPOSAL.json")
        for segment in profile["segments"]:
            self.assertNotIn("age_range", segment)
            self.assertNotIn("platform", segment)
        self.assertIn("source position 4", profile["age_and_platform_boundary"])
        self.assertIn("position 5", profile["age_and_platform_boundary"])

    def test_audience_evidence_is_explicitly_hypothesis_or_unknown(self):
        profile = load_json("AUDIENCE_PROFILE_PROPOSAL.json")
        for segment in profile["segments"]:
            self.assertEqual(set(segment["field_evidence"]), {
                "needs", "motivations", "viewing_context", "barriers"
            })
            self.assertIn("LOW", segment["evidence_strength"])
            for field, label in segment["field_evidence"].items():
                self.assertIn(label, {"HYPOTHESIS", "UNKNOWN"})

    def test_all_project_evidence_references_exist(self):
        profile = load_json("AUDIENCE_PROFILE_PROPOSAL.json")
        for segment in profile["segments"]:
            for ref in segment["evidence_refs"]:
                self.assertTrue((ROOT / ref).is_file(), ref)


if __name__ == "__main__":
    unittest.main()
