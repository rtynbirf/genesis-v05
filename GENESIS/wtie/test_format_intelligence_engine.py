"""Regression tests for DEV-FIE-001 / SRC-POS-0001."""
import unittest

from format_intelligence_engine import validate_format_hypotheses


def hypothesis(hid="H1", **overrides):
    item = {
        "hypothesis_id": hid,
        "source_format_label": "SHORT_FILM",
        "work_form": "STANDALONE_SHORTFORM",
        "narrative_structure": "SELF_CONTAINED",
        "content_modes": ["NARRATIVE"],
        "evidence_state": "HYPOTHESIS",
        "decision_state": "EXPLORE",
        "rationale": "A bounded story can be tested as a self-contained short.",
        "assumptions": ["The story has one central dramatic turn."],
        "evidence_refs": [],
    }
    item.update(overrides)
    return item


class FormatIntelligenceTests(unittest.TestCase):
    def test_preserves_multiple_alternatives_without_choosing_winner(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis("SHORT"),
            hypothesis("SERIES", source_format_label="SERIES",
                       work_form="SERIAL_WORK", narrative_structure="EPISODIC"),
        ]})
        self.assertIsNone(result["automatic_winner"])
        self.assertEqual(len(result["hypotheses"]), 2)

    def test_episode_is_not_forced_to_be_standalone(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis(source_format_label="EPISODE", work_form="EPISODE_UNIT",
                       parent_work_id="SERIES-01")
        ]})
        self.assertEqual(result["errors"], [])

    def test_missing_parent_for_episode_is_a_warning_not_fatal(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis(source_format_label="EPISODE", work_form="EPISODE_UNIT")
        ]})
        self.assertTrue(any("parent_work_id" in x for x in result["warnings"]))

    def test_educational_mode_is_orthogonal_but_inconsistency_is_flagged(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis(source_format_label="EDUCATIONAL_VIDEO",
                       work_form="VIDEO_ASSET", content_modes=["NARRATIVE"])
        ]})
        self.assertTrue(any("educational label" in x for x in result["warnings"]))

    def test_sourced_evidence_requires_provenance(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis(evidence_state="SOURCED", decision_state="PROVISIONAL")
        ]})
        self.assertTrue(any("evidence_refs" in x for x in result["errors"]))

    def test_unknown_evidence_cannot_be_approved(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis(evidence_state="UNKNOWN", decision_state="APPROVED")
        ]})
        self.assertTrue(any("UNKNOWN evidence" in x for x in result["errors"]))

    def test_rejects_duplicate_ids(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis("DUP"), hypothesis("DUP")
        ]})
        self.assertTrue(any("duplicate hypothesis_id" in x for x in result["errors"]))

    def test_adjacent_positions_are_handoffs_not_decisions(self):
        result = validate_format_hypotheses({
            "hypotheses": [hypothesis()],
            "primary_purpose": "EDUCATION",
            "audience": "CHILDREN",
            "duration": 7,
        })
        self.assertEqual(result["status"], "NEEDS_DISCOVERY")
        self.assertEqual(result["out_of_scope_handoffs"]["primary_purpose"], 2)

    def test_invalid_taxonomy_is_rejected(self):
        result = validate_format_hypotheses({"hypotheses": [
            hypothesis(work_form="MAGIC_PIPELINE")
        ]})
        self.assertTrue(result["errors"])

    def test_empty_discovery_does_not_invent_a_format(self):
        result = validate_format_hypotheses({"hypotheses": []})
        self.assertEqual(result["status"], "NEEDS_DISCOVERY")
        self.assertIsNone(result["automatic_winner"])


if __name__ == "__main__":
    unittest.main()
