import unittest
from audience_engine import validate_audience_profile


class TestAudienceEngine(unittest.TestCase):
    def valid_profile(self):
        return {
            "includes_children": True,
            "child_research_safeguards": {
                "guardian_consent": True,
                "data_minimization": True,
                "age_appropriate_method": True,
            },
            "segments": [{
                "segment_id": "CHILD-VIEWER",
                "role": "VIEWER",
                "priority": "PRIMARY",
                "priority_rationale": "The child is the intended viewer; caregiver is a separate support role.",
                "confidence": "MEDIUM",
                "needs": ["clear visual storytelling"],
                "motivations": ["curiosity"],
                "viewing_context": ["CO_VIEWING"],
                "barriers": ["dense on-screen text"],
                "field_evidence": {"needs": "HYPOTHESIS", "motivations": "HYPOTHESIS",
                                 "viewing_context": "HYPOTHESIS", "barriers": "HYPOTHESIS"},
            }, {
                "segment_id": "ADULT-COVIEWER",
                "role": "CAREGIVER",
                "priority": "SECONDARY",
                "confidence": "MEDIUM",
                "needs": ["understandable context"],
                "motivations": ["support the child"],
                "viewing_context": ["CO_VIEWING"],
                "barriers": [],
                "field_evidence": {"needs": "HYPOTHESIS", "motivations": "HYPOTHESIS",
                                 "viewing_context": "HYPOTHESIS", "barriers": "UNKNOWN"},
            }]
        }

    def test_separates_child_viewer_and_caregiver(self):
        result = validate_audience_profile(self.valid_profile())
        self.assertEqual(result["primary_viewer_segment_ids"], ["CHILD-VIEWER"])
        self.assertEqual(result["status"], "NEEDS_RESEARCH")

    def test_requires_primary_viewer(self):
        data = self.valid_profile()
        data["segments"][0]["priority"] = "SECONDARY"
        result = validate_audience_profile(data)
        self.assertTrue(any("PRIMARY VIEWER" in e for e in result["errors"]))

    def test_requires_child_safeguards(self):
        data = self.valid_profile()
        data["child_research_safeguards"]["guardian_consent"] = False
        result = validate_audience_profile(data)
        self.assertTrue(any("guardian consent" in e for e in result["errors"]))

    def test_rejects_synthetic_only_primary_persona(self):
        data = self.valid_profile()
        data["segments"][0]["synthetic_only"] = True
        result = validate_audience_profile(data)
        self.assertTrue(any("synthetic-only" in e for e in result["errors"]))

    def test_requires_evidence_label_for_every_audience_dimension(self):
        data = self.valid_profile()
        del data["segments"][0]["field_evidence"]["barriers"]
        result = validate_audience_profile(data)
        self.assertTrue(any("missing evidence label for barriers" in e
                            for e in result["errors"]))

    def test_rejects_empty_segment_register(self):
        data = self.valid_profile()
        data["segments"] = []
        result = validate_audience_profile(data)
        self.assertTrue(any("at least one audience segment" in e
                            for e in result["errors"]))

    def test_requires_rationale_for_primary_viewer(self):
        data = self.valid_profile()
        del data["segments"][0]["priority_rationale"]
        result = validate_audience_profile(data)
        self.assertTrue(any("priority_rationale" in e for e in result["errors"]))

    def test_empty_audience_field_must_be_explicitly_unknown(self):
        data = self.valid_profile()
        data["segments"][1]["barriers"] = []
        data["segments"][1]["field_evidence"]["barriers"] = "OBSERVED"
        result = validate_audience_profile(data)
        self.assertTrue(any("empty barriers must be explicitly labelled UNKNOWN" in e
                            for e in result["errors"]))

    def test_routes_age_and_platform_out_of_scope(self):
        data = self.valid_profile()
        data["segments"][0]["age_range"] = "5-7"
        data["segments"][0]["platform"] = "YouTube"
        result = validate_audience_profile(data)
        self.assertTrue(any("item 4" in w for w in result["warnings"]))
        self.assertTrue(any("item 5" in w for w in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
