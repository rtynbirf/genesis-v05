import unittest
from subgenre_engine import validate_subgenre_map


class TestSubgenreEngine(unittest.TestCase):
    def base(self):
        return {
            "parent_genre_record": {"status": "APPROVED"},
            "components": [
                {"component_id": "adventure", "role": "PRIMARY",
                 "narrative_function": "drives the quest",
                 "evidence": ["goal", "obstacles"]},
                {"component_id": "mystery", "role": "SUPPORTING",
                 "narrative_function": "structures discovery",
                 "evidence": ["clues", "reveal"]}
            ],
            "relations": [{"from": "adventure", "to": "mystery",
                           "type": "FUSION_WITH",
                           "rationale": "clues propel the quest"}],
            "audience_promise_reviewed": True,
            "age_suitability_reviewed": True,
            "compatibility_reviewed": True,
            "human_approved": True
        }

    def test_complete_map(self):
        self.assertEqual(validate_subgenre_map(self.base())["status"],
                         "READY_FOR_APPROVAL")

    def test_requires_approved_parent(self):
        d = self.base()
        d["parent_genre_record"]["status"] = "PROPOSED"
        self.assertEqual(validate_subgenre_map(d)["status"], "BLOCKED")

    def test_unknown_relation_endpoint(self):
        d = self.base()
        d["relations"][0]["to"] = "missing"
        self.assertEqual(validate_subgenre_map(d)["status"], "BLOCKED")

    def test_fusion_requires_rationale(self):
        d = self.base()
        d["relations"][0]["rationale"] = ""
        self.assertIn("rationale", " ".join(
            validate_subgenre_map(d)["warnings"]))

    def test_age_review_is_independent(self):
        d = self.base()
        d["age_suitability_reviewed"] = False
        self.assertIn("independently", " ".join(
            validate_subgenre_map(d)["warnings"]))


if __name__ == "__main__":
    unittest.main()
