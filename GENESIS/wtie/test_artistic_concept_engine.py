import unittest
from artistic_concept_engine import validate_artistic_concept


class TestArtisticConceptEngine(unittest.TestCase):
    def base(self):
        return {
            "artistic_thesis": "A world whose visual logic expresses curiosity",
            "audience_experience": "Wonder and emotional clarity",
            "world_contract": "Stylized physics with consistent rules",
            "concept_direction": "Character-led visual storytelling",
            "proof_of_concept": "Three representative scene tests",
            "narrative_functions": ["shape language reveals character"],
            "reference_provenance": ["source and license recorded"],
            "invariants": ["character silhouette identity"],
            "flexible_variables": ["background texture"],
            "alternatives_considered": ["direction A", "direction B"],
            "upstream_items_1_to_8_approved": True,
            "representative_scene_tested": True,
            "rights_reviewed": True, "feasibility_reviewed": True,
            "human_creative_approved": True
        }

    def test_valid_record(self):
        self.assertEqual(validate_artistic_concept(self.base())["status"],
                         "READY_FOR_APPROVAL")

    def test_requires_upstream_approval(self):
        r = self.base()
        r["upstream_items_1_to_8_approved"] = False
        self.assertEqual(validate_artistic_concept(r)["status"], "BLOCKED")

    def test_requires_artistic_thesis(self):
        r = self.base()
        r["artistic_thesis"] = ""
        self.assertEqual(validate_artistic_concept(r)["status"], "BLOCKED")

    def test_requires_representative_scene_test(self):
        r = self.base()
        r["representative_scene_tested"] = False
        self.assertIn("representative scene", " ".join(
            validate_artistic_concept(r)["warnings"]))

    def test_human_approval_is_mandatory(self):
        r = self.base()
        r["human_creative_approved"] = False
        self.assertIn("approval pending", " ".join(
            validate_artistic_concept(r)["warnings"]))


if __name__ == "__main__":
    unittest.main()
