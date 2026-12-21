import unittest

from item_061_concept_comparison import (
    DIMENSIONS,
    MAX_LEVEL,
    SOURCE_TITLE,
    compare_concepts,
    dominates,
)


def variant(i):
    return {
        "variant_id": f"V{i}",
        "working_title": f"Concept {i}",
        "core_premise": f"Premise {i}",
        "central_idea": f"Idea {i}",
        "theme_expression": f"Theme {i}",
        "protagonist": f"Hero {i}",
        "protagonist_goal": f"Goal {i}",
        "opposing_force": f"Opposition {i}",
        "central_conflict": f"Conflict {i}",
        "world_and_setting": f"World {i}",
        "distinctive_mechanism": f"Mechanism {i}",
        "emotional_promise": f"Emotion {i}",
        "visual_promise": f"Visual {i}",
        "logline": f"Logline {i}",
        "story_direction": f"Direction {i}",
        "ending_direction": f"Ending {i}",
        "tradeoffs": f"Tradeoffs {i}",
        "departure_from_source": f"Departure {i}",
    }


def package():
    from item_060_concept_variants import compile_concept_variants
    return compile_concept_variants({
        "synopsis_package": {
            "item_id": "GEN-PROD-059",
            "project_id": "P-61",
            "synopsis_sha256": "synopsis-hash",
            "working_title": "The Last Gate",
            "approval_status": "NOT_APPROVED",
        },
        "variant_brief": {
            "creative_goal": "Explore three ways to dramatize a flood crisis",
            "non_negotiable_elements": "Divided river town and ethical choice",
            "permitted_change_space": "Genre, protagonist, setting and ending",
            "target_audience": "Family audience",
            "format": "Feature film",
            "constraints": "No unsupported technical claims",
            "variant_count_rationale": "Three distinct dramatic engines",
        },
        "variants": [variant(1), variant(2), variant(3)],
        "author": "Writer A",
        "reviewer": "Editor B",
    })


def inputs(scores=None):
    pkg = package()
    if scores is None:
        scores = {
            "V1": {"originality": 3, "expressiveness": 4, "feasibility": 3, "potential": 4},
            "V2": {"originality": 4, "expressiveness": 4, "feasibility": 2, "potential": 4},
            "V3": {"originality": 2, "expressiveness": 2, "feasibility": 3, "potential": 3},
        }
    return {
        "variants_package": pkg,
        "variants_package_sha256": pkg["variants_sha256"],
        "assessments": [
            {
                "variant_id": vid,
                "dimensions": dict(dims),
                "rationale": f"Panel assessment of {vid}",
                "evidence_refs": [f"EVID-{vid}"],
                "assessed_by": "Panel Lead",
            }
            for vid, dims in scores.items()
        ],
        "assessor": "Panel Lead",
        "independent_reviewer": "Editor B",
    }


class ConceptComparison061Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE,
                         "Сравнение концепций по оригинальности, выразительности, "
                         "реализуемости и потенциалу.")

    def test_pareto_front_non_dominated(self):
        result = compare_concepts(inputs())
        # V3 is dominated by V1 (V1 >= V3 everywhere, strictly better in
        # originality and expressiveness), so V3 must be off the front.
        self.assertIn("V3", result["dominated_variants"])
        self.assertNotIn("V3", result["pareto_front"])

    def test_front_records_dominance_reason(self):
        result = compare_concepts(inputs())
        pair = next(p for p in result["dominance_pairs"] if p["dominated"] == "V3")
        self.assertEqual(pair["dominates"], "V1")
        self.assertIn("originality", pair["strictly_better_in"])

    def test_incomparable_variants_share_front(self):
        result = compare_concepts(inputs())
        # V1 and V2 are incomparable: both stay on the front.
        self.assertIn("V1", result["pareto_front"])
        self.assertIn("V2", result["pareto_front"])

    def test_no_scalar_score_field(self):
        result = compare_concepts(inputs())
        self.assertNotIn("quality_score", result)
        for assessment in result["assessments"]:
            self.assertEqual(set(assessment["dimensions"]), set(DIMENSIONS))

    def test_dominance_utility(self):
        a = {d: 3 for d in DIMENSIONS}
        b = {d: 2 for d in DIMENSIONS}
        self.assertEqual(dominates(a, b), (True, list(DIMENSIONS)))
        self.assertEqual(dominates(b, a), (False, []))

    def test_equal_levels_no_dominance(self):
        a = {d: 3 for d in DIMENSIONS}
        self.assertEqual(dominates(a, dict(a)), (False, []))

    def test_deterministic_hash(self):
        first = compare_concepts(inputs())
        second = compare_concepts(inputs())
        self.assertEqual(first["comparison_sha256"], second["comparison_sha256"])

    def test_stays_unselected_and_unapproved(self):
        result = compare_concepts(inputs())
        self.assertEqual(result["selection_status"], "NOT_SELECTED")
        self.assertEqual(result["approval_status"], "NOT_APPROVED")

    def test_sha_binding_enforced(self):
        data = inputs()
        data["variants_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_wrong_upstream_item(self):
        data = inputs()
        data["variants_package"]["item_id"] = "GEN-PROD-059"
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_preselected_upstream_rejected(self):
        data = inputs()
        data["variants_package"]["selection_status"] = "SELECTED"
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_missing_assessment(self):
        data = inputs()
        data["assessments"] = data["assessments"][:2]
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_unknown_variant_assessment(self):
        data = inputs()
        data["assessments"][2]["variant_id"] = "V9"
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_duplicate_assessment(self):
        data = inputs()
        data["assessments"][2]["variant_id"] = "V1"
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_level_out_of_range(self):
        data = inputs()
        data["assessments"][0]["dimensions"]["originality"] = MAX_LEVEL + 1
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_boolean_level_rejected(self):
        data = inputs()
        data["assessments"][0]["dimensions"]["potential"] = True
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_missing_dimension(self):
        data = inputs()
        del data["assessments"][0]["dimensions"]["feasibility"]
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_empty_evidence_rejected(self):
        data = inputs()
        data["assessments"][0]["evidence_refs"] = []
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_same_assessor_and_reviewer(self):
        data = inputs()
        data["independent_reviewer"] = "Panel Lead"
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_empty_rationale_rejected(self):
        data = inputs()
        data["assessments"][0]["rationale"] = "   "
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["quality_score"] = 42
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_missing_input_field(self):
        data = inputs()
        del data["assessor"]
        with self.assertRaises(ValueError):
            compare_concepts(data)


class CriticalThresholdVetoTests(unittest.TestCase):
    """Outranking veto (ELECTRE discordance) — wave 2, world-practice integration."""

    def test_veto_removes_undominated_variant_from_front(self):
        data = inputs()
        data["critical_thresholds"] = {"feasibility": 3}
        result = compare_concepts(data)
        self.assertEqual(result["pareto_front"], ["V1"])
        self.assertEqual(result["vetoed_variants"], [{
            "variant_id": "V2", "dimension": "feasibility",
            "level": 2, "critical_threshold": 3,
        }])
        self.assertEqual(result["critical_thresholds"], {"feasibility": 3})

    def test_vetoed_variant_listed_in_dominance_not_front(self):
        data = inputs()
        data["critical_thresholds"] = {"originality": 3}
        result = compare_concepts(data)
        # V3 (originality 2) was already dominated; the veto must not resurrect it.
        self.assertNotIn("V3", result["pareto_front"])
        self.assertIn("V3", result["dominated_variants"])

    def test_empty_thresholds_change_nothing(self):
        data = inputs()
        data["critical_thresholds"] = {}
        result = compare_concepts(data)
        self.assertEqual(result["vetoed_variants"], [])
        self.assertEqual(result["pareto_front"], compare_concepts(inputs())["pareto_front"])

    def test_unknown_threshold_dimension_rejected(self):
        data = inputs()
        data["critical_thresholds"] = {"style": 3}
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_non_integer_threshold_rejected(self):
        data = inputs()
        data["critical_thresholds"] = {"feasibility": 2.5}
        with self.assertRaises(ValueError):
            compare_concepts(data)

    def test_threshold_out_of_scale_rejected(self):
        data = inputs()
        data["critical_thresholds"] = {"feasibility": 6}
        with self.assertRaises(ValueError):
            compare_concepts(data)


if __name__ == "__main__":
    unittest.main()
