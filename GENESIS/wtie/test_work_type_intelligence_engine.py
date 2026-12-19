import unittest
from work_type_intelligence_engine import validate_work_form


class TestWorkTypeIntelligenceEngine(unittest.TestCase):
    def base(self):
        return {
            "profile_id": "TEST-001",
            "narrative_structure": "episodic",
            "scale": "short",
            "unit_role": "episode",
            "content_modes": ["animation"],
            "intent_modes": ["education", "entertainment"],
            "delivery_targets": [],
            "runtime": None,
            "approval_status": "PROPOSED",
            "alternatives": [{"id": "ALT-1", "status": "RETAINED"}],
            "provenance": {"source": "test"},
        }

    def test_orthogonal_facets_can_coexist(self):
        result = validate_work_form(self.base())
        self.assertEqual(result["status"], "READY_FOR_REVIEW")
        self.assertEqual(result["engine_id"], "DEV-WTIE-001-INTAKE")
        self.assertEqual(result["facets"]["intent_modes"], ["EDUCATION", "ENTERTAINMENT"])
        self.assertEqual(result["facets"]["content_modes"], ["ANIMATION"])

    def test_missing_values_remain_unknown(self):
        data = self.base()
        del data["scale"]
        result = validate_work_form(data)
        self.assertEqual(result["facets"]["scale"], "UNKNOWN")

    def test_does_not_infer_platform_or_runtime(self):
        result = validate_work_form(self.base())
        self.assertEqual(result["facets"]["delivery_targets"], [])
        self.assertIsNone(result["runtime"])

    def test_rejects_unknown_dimension_value(self):
        data = self.base()
        data["scale"] = "BLOCKBUSTER"
        self.assertEqual(validate_work_form(data)["status"], "INVALID")

    def test_rejects_non_list_facet(self):
        data = self.base()
        data["content_modes"] = "ANIMATION"
        self.assertTrue(any("must be a list" in e for e in validate_work_form(data)["errors"]))

    def test_approved_requires_authority_and_rationale(self):
        data = self.base()
        data["approval_status"] = "APPROVED"
        result = validate_work_form(data)
        self.assertTrue(any("approved_by" in e for e in result["errors"]))
        self.assertTrue(any("decision_rationale" in e for e in result["errors"]))

    def test_runtime_must_be_positive(self):
        data = self.base()
        data["runtime"] = 0
        self.assertTrue(any("positive number" in e for e in validate_work_form(data)["errors"]))

    def test_boolean_runtime_is_rejected(self):
        data = self.base()
        data["runtime"] = True
        self.assertTrue(any("not boolean" in e for e in validate_work_form(data)["errors"]))

    def test_preserves_alternatives(self):
        result = validate_work_form(self.base())
        self.assertEqual(len(result["alternatives"]), 1)


if __name__ == "__main__":
    unittest.main()
