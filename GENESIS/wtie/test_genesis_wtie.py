import unittest

from genesis_wtie import work_type_intelligence_engine, reclassification_impact


class TestWTIE(unittest.TestCase):
    def test_educational_series_profile(self):
        result = work_type_intelligence_engine({
            "work_form": "SERIES",
            "purpose": ["EDUCATION", "ENTERTAINMENT"],
            "narrative": "EPISODIC",
            "units": ["SEASON", "EPISODE", "SEQUENCE", "SCENE", "SHOT"],
            "medium": "3D",
            "distribution": ["WEB", "EDUCATIONAL_PLATFORM"],
            "deliverables": ["MAIN_RELEASE", "TRAILER", "VERTICAL_CUT"],
        })
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["hierarchy"],
                         ["PROJECT", "SEASON", "EPISODE", "SEQUENCE", "SCENE", "SHOT"])
        self.assertIn("LEARNING_OBJECTIVES_AND_EDUCATIONAL_QA",
                      result["production_branches"])
        self.assertIn("DERIVATIVE_DELIVERABLE_QA", result["production_branches"])

    def test_episode_without_series_context_is_rejected(self):
        result = work_type_intelligence_engine({
            "work_form": "SHORT_FILM", "units": ["EPISODE"],
            "purpose": "EDUCATION", "medium": "2D"
        })
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertTrue(any("EPISODE requires" in e for e in result["errors"]))

    def test_season_on_feature_is_rejected(self):
        result = work_type_intelligence_engine({
            "work_form": "FEATURE", "units": ["SEASON", "SEQUENCE"],
            "purpose": "ENTERTAINMENT", "medium": "3D"
        })
        self.assertTrue(any("SEASON is only valid" in e for e in result["errors"]))

    def test_unknowns_are_not_guessed(self):
        result = work_type_intelligence_engine({})
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("work_form", result["critical_unknowns"])
        self.assertEqual(result["profile"]["medium"], ["UNKNOWN"])

    def test_reclassification_is_impact_tracked(self):
        old = {"profile": {"work_form": ["SHORT_FILM"], "medium": ["2D"]}}
        new = {"profile": {"work_form": ["SERIES"], "medium": ["3D"]}}
        impact = reclassification_impact(old, new)
        self.assertEqual(impact["changed_dimensions"], ["medium", "work_form"])
        self.assertTrue(impact["requires_review"])


if __name__ == "__main__":
    unittest.main()
