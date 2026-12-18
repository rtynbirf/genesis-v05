import unittest
from age_engine import validate_age_profile


class TestAgeEngine(unittest.TestCase):
    def band(self):
        return {
            "band_id": "PRIMARY-BAND",
            "min_age_months": 60,
            "max_age_months": 83,
            "intended_role": "PRIMARY",
            "confidence": "MEDIUM",
            "rationale": "Provisional candidate pending audience testing",
            "developmental_dimensions": {
                "language": "review", "narrative": "review",
                "attention_load": "review", "memory_load": "review",
                "symbolic_reasoning": "review", "socio_emotional": "review",
                "sensory": "review", "autonomy": "review"
            },
            "content_suitability": {
                "themes": "review", "fear_threat": "review",
                "violence": "review", "language": "review",
                "sensory_intensity": "review", "pace": "review",
                "complexity": "review", "imitation_risk": "review",
                "commercial_pressure": "review"
            },
            "viewing_assumption": "CO_VIEWING",
            "caregiver_scaffolding": "RECOMMENDED",
            "evidence_type": "HYPOTHESIS"
        }

    def test_valid_proposal_requires_research(self):
        result = validate_age_profile({"age_bands": [self.band()]})
        self.assertEqual(result["status"], "NEEDS_RESEARCH")

    def test_rejects_reversed_range(self):
        band = self.band()
        band["min_age_months"], band["max_age_months"] = 90, 60
        result = validate_age_profile({"age_bands": [band]})
        self.assertTrue(any("max_age_months" in e for e in result["errors"]))

    def test_requires_exactly_one_primary_band(self):
        band = self.band()
        band["intended_role"] = "SECONDARY"
        result = validate_age_profile({"age_bands": [band]})
        self.assertTrue(any("exactly one PRIMARY" in e for e in result["errors"]))

    def test_rejects_synthetic_only_primary_band(self):
        band = self.band()
        band["synthetic_only"] = True
        result = validate_age_profile({"age_bands": [band]})
        self.assertTrue(any("synthetic-only" in e for e in result["errors"]))

    def test_child_testing_requires_safeguards(self):
        result = validate_age_profile({
            "uses_child_testing": True, "age_bands": [self.band()]
        })
        self.assertTrue(any("guardian consent" in e for e in result["errors"]))


if __name__ == "__main__":
    unittest.main()
