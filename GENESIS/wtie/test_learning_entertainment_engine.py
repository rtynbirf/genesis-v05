import unittest
from learning_entertainment_engine import validate_learning_entertainment_record


class TestLearningEntertainmentEngine(unittest.TestCase):
    def base(self):
        return {
            "primary_purpose": "Educational science adventure",
            "audience_profile_ref": "AUDIENCE-v1",
            "balance_statement": "Learning embedded in character-led adventure",
            "content_truth_table_ref": "FACTS-v1",
            "evaluation_protocol": "Age-appropriate comprehension and transfer checks",
            "learning_objectives": ["recognize buoyancy through a visual experiment"],
            "narrative_integration": ["character solves a story problem using buoyancy"],
            "entertainment_beats": ["comic mishap", "discovery"],
            "accessibility_checks": ["visual demonstration", "clear narration"],
            "upstream_items_1_to_10_approved": True,
            "factual_claims_verified": True,
            "claims_guaranteed_learning": False,
            "fiction_reality_reviewed": True,
            "minor_audience": True, "safeguarding_reviewed": True,
            "human_creative_approved": True
        }

    def test_valid_record(self):
        self.assertEqual(validate_learning_entertainment_record(self.base())["status"],
                         "READY_FOR_APPROVAL")

    def test_requires_upstream_approval(self):
        r = self.base()
        r["upstream_items_1_to_10_approved"] = False
        self.assertEqual(validate_learning_entertainment_record(r)["status"], "BLOCKED")

    def test_requires_verified_facts(self):
        r = self.base()
        r["factual_claims_verified"] = False
        self.assertEqual(validate_learning_entertainment_record(r)["status"], "BLOCKED")

    def test_rejects_guaranteed_learning_claim(self):
        r = self.base()
        r["claims_guaranteed_learning"] = True
        self.assertEqual(validate_learning_entertainment_record(r)["status"], "BLOCKED")

    def test_minor_safeguarding_review(self):
        r = self.base()
        r["safeguarding_reviewed"] = False
        self.assertIn("safeguarding", " ".join(
            validate_learning_entertainment_record(r)["warnings"]))


if __name__ == "__main__":
    unittest.main()
