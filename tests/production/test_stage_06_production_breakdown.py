import unittest

from GENESIS.production.stages.stage_06_production_breakdown import build_breakdown_package, validate_breakdown_inputs

def valid_payload():
    return {
        "scene_breakdown": [{"scene_id": "SC-01", "summary": "Child discovers a bubble"}],
        "shot_breakdown": [{"shot_id": "SH-01", "scene_id": "SC-01", "description": "Close-up of the bubble", "shot_type": "close_up"}],
        "shot_count": 1,
        "shot_characters": {"SH-01": ["Child"]},
        "shot_props": {"SH-01": ["Magnifier"]},
        "shot_locations": {"SH-01": "Laboratory"},
        "shot_environment": {"SH-01": ["Floating bubbles"]},
        "complex_animation_actions": {"SH-01": ["Bubble deforms and rebounds"]},
        "character_interactions": {"SH-01": ["Child tracks bubble with eyes"]},
        "prop_interactions": {"SH-01": ["Child raises magnifier"]},
        "physical_effects": {"SH-01": ["Bubble surface tension"]},
        "visual_effects": {"SH-01": ["Soft highlight shimmer"]},
        "technical_requirements": {"SH-01": ["Transparent surface shader"]},
        "required_assets": [{"asset_id": "AST-1", "asset_type": "prop", "description": "Magnifier"}],
        "reusable_assets": [],
        "new_assets": [{"asset_id": "AST-1N", "asset_type": "effect", "description": "Bubble shader"}],
        "dependencies": [{"source_id": "SH-01", "depends_on": "AST-1", "dependency_type": "asset"}],
        "shot_complexity": {"SH-01": 3},
        "production_costs": {"SH-01": {"estimate": 2.5, "unit": "artist_days"}},
        "production_risks": [{"risk_id": "R-1", "description": "Transparent sorting", "severity": "medium", "mitigation": "Render test"}],
        "shot_list_artifact": "Shot list document",
        "asset_breakdown_artifact": "Asset breakdown document",
        "production_breakdown_artifact": "Production breakdown document",
        "initial_production_queue": [{"task_id": "TASK-1", "shot_id": "SH-01", "owner": "layout", "dependencies": ["AST-1"]}],
    }

class Stage06BreakdownTests(unittest.TestCase):
    def test_valid_package_is_ready_for_planning(self):
        result = build_breakdown_package(valid_payload(), script_package_sha256="b" * 64)
        self.assertEqual(result["status"], "READY_FOR_PRODUCTION_PLANNING")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(result["source_items"], list(range(126, 150)))
        self.assertEqual(len(result["sha256"]), 64)

    def test_shot_count_must_match(self):
        payload = valid_payload()
        payload["shot_count"] = 2
        self.assertTrue(any(x["code"] == "SHOT_COUNT_MISMATCH" for x in validate_breakdown_inputs(payload)))

    def test_unknown_scene_is_rejected(self):
        payload = valid_payload()
        payload["shot_breakdown"][0]["scene_id"] = "SC-404"
        self.assertTrue(any(x["code"] == "UNKNOWN_SCENE_REFERENCE" for x in validate_breakdown_inputs(payload)))

    def test_unknown_shot_in_queue_is_rejected(self):
        payload = valid_payload()
        payload["initial_production_queue"][0]["shot_id"] = "SH-404"
        self.assertTrue(any(x["code"] == "UNKNOWN_SHOT_REFERENCE" for x in validate_breakdown_inputs(payload)))

    def test_invalid_upstream_hash_blocks_package(self):
        result = build_breakdown_package(valid_payload(), script_package_sha256="bad")
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_EVIDENCE" for x in result["validation_issues"]))

if __name__ == "__main__":
    unittest.main()
