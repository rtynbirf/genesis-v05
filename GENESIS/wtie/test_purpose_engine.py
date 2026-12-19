import unittest
from purpose_engine import validate_purpose_charter


class TestPurposeEngine(unittest.TestCase):
    def valid(self):
        return {"purpose_domain": "EDUCATION", "learning_objectives_handoff": True,
                "objectives": [{
                    "objective_id": "OBJ-1", "statement": "Help viewers understand the core idea",
                    "original_wording": "Help viewers understand the core idea",
                    "priority": "PRIMARY",
                    "level": "AUDIENCE_EXPERIENCE", "evidence_type": "QUALITATIVE",
                    "attribution": "CONTRIBUTORY",
                    "success_criteria": "Independent viewer interviews show the core idea is understood",
                    "measurement_method": "Structured post-view interview",
                    "metrics": ["COMPREHENSION"],
                }]}

    def test_valid_primary_goal(self):
        result = validate_purpose_charter(self.valid())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["primary_objective_ids"], ["OBJ-1"])

    def test_requires_exactly_one_primary(self):
        data = self.valid()
        data["objectives"][0]["priority"] = "SECONDARY"
        self.assertTrue(any("exactly one PRIMARY" in e
                            for e in validate_purpose_charter(data)["errors"]))

    def test_rejects_quantitative_without_method(self):
        data = self.valid()
        data["objectives"][0]["evidence_type"] = "QUANTITATIVE"
        data["objectives"][0]["measurement_method"] = ""
        self.assertTrue(any("requires measurement_method" in e
                            for e in validate_purpose_charter(data)["errors"]))

    def test_flags_vanity_metrics(self):
        data = self.valid()
        data["objectives"][0]["metrics"] = ["VIEWS", "LIKES"]
        result = validate_purpose_charter(data)
        self.assertTrue(any("vanity metrics" in w for w in result["warnings"]))

    def test_rejects_non_list_metrics(self):
        data = self.valid()
        data["objectives"][0]["metrics"] = "COMPREHENSION"
        result = validate_purpose_charter(data)
        self.assertTrue(any("metrics must be a list" in e for e in result["errors"]))

    def test_rejects_missing_objective_statement(self):
        data = self.valid()
        data["objectives"][0]["statement"] = " "
        result = validate_purpose_charter(data)
        self.assertTrue(any("missing objective statement" in e for e in result["errors"]))

    def test_requires_original_wording_for_traceability(self):
        data = self.valid()
        del data["objectives"][0]["original_wording"]
        result = validate_purpose_charter(data)
        self.assertTrue(any("missing original_wording" in e for e in result["errors"]))

    def test_requires_rationale_for_declared_goal_conflict(self):
        data = self.valid()
        data["objectives"].append({
            "objective_id": "OBJ-2", "statement": "Keep the episode under two minutes",
            "original_wording": "Keep the episode under two minutes",
            "priority": "SECONDARY", "level": "WORK_OUTPUT",
            "evidence_type": "QUALITATIVE", "attribution": "DIRECT",
            "success_criteria": "Runtime is under two minutes",
            "conflicts_with": ["OBJ-1"],
        })
        result = validate_purpose_charter(data)
        self.assertTrue(any("conflict_rationale" in e for e in result["errors"]))

    def test_rejects_unknown_conflict_reference(self):
        data = self.valid()
        data["objectives"][0]["conflicts_with"] = ["OBJ-MISSING"]
        data["objectives"][0]["conflict_rationale"] = "Potential scope trade-off"
        result = validate_purpose_charter(data)
        self.assertTrue(any("unknown objective OBJ-MISSING" in e for e in result["errors"]))

    def test_rejects_unsupported_causal_claim(self):
        data = self.valid()
        data["objectives"][0]["attribution"] = "WEAK"
        data["objectives"][0]["claims_causation"] = True
        self.assertTrue(any("causal claim" in e
                            for e in validate_purpose_charter(data)["errors"]))


if __name__ == "__main__":
    unittest.main()
