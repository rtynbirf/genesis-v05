import unittest
from emotional_experience_engine import validate_emotional_experience


class TestEmotionalExperienceEngine(unittest.TestCase):
    def base(self):
        return {
            "intended_experience": "Curiosity, empathy and reassuring discovery",
            "audience_profile_ref": "AUDIENCE-v1",
            "artistic_concept_ref": "ACSIE-009-v1",
            "emotional_arc_summary": "wonder to uncertainty to discovery to calm",
            "test_protocol": "consented age-appropriate animatic screening",
            "emotional_beats": [{"scene": "S01", "cause": "new discovery"}],
            "audiovisual_contributions": ["acting", "sound", "composition"],
            "age_safeguards": ["no prolonged distress"],
            "uncertainties": ["individual response varies"],
            "upstream_items_1_to_9_approved": True,
            "claims_guaranteed_emotion": False,
            "minor_audience": True, "safeguarding_reviewed": True,
            "ethical_testing_reviewed": True, "human_creative_approved": True
        }

    def test_valid_record(self):
        self.assertEqual(validate_emotional_experience(self.base())["status"],
                         "READY_FOR_APPROVAL")

    def test_requires_upstream_approval(self):
        r = self.base()
        r["upstream_items_1_to_9_approved"] = False
        self.assertEqual(validate_emotional_experience(r)["status"], "BLOCKED")

    def test_rejects_guaranteed_emotion_claim(self):
        r = self.base()
        r["claims_guaranteed_emotion"] = True
        self.assertEqual(validate_emotional_experience(r)["status"], "BLOCKED")

    def test_minor_safeguarding_review(self):
        r = self.base()
        r["safeguarding_reviewed"] = False
        self.assertIn("safeguarding", " ".join(
            validate_emotional_experience(r)["warnings"]))

    def test_requires_emotional_beats(self):
        r = self.base()
        r["emotional_beats"] = []
        self.assertIn("emotional_beats", " ".join(
            validate_emotional_experience(r)["warnings"]))


if __name__ == "__main__":
    unittest.main()
