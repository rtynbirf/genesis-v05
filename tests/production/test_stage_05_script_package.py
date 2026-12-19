import unittest

from GENESIS.production.stages.stage_05_script_package import build_script_package, validate_script_inputs

def valid_payload():
    scene = {"scene_id": "SC-01", "sequence_id": "SQ-01", "slugline": "INT. LAB — DAY", "description": "The child discovers a strange bubble."}
    return {
        "screenplay_outline": "A curious child investigates a bubble and learns how films work.",
        "acts": [{"act_id": "ACT-1", "purpose": "Setup"}],
        "sequences": [{"sequence_id": "SQ-01", "act_id": "ACT-1", "purpose": "Discovery"}],
        "scenes": [scene],
        "scene_drafts": [{"scene_id": "SC-01", "action": "The child leans closer.", "dialogue_lines": ["What is that?"]}],
        "scene_settings": {"SC-01": {"location": "Laboratory", "time": "Day"}},
        "scene_participants": {"SC-01": ["Child"]},
        "scene_goals": {"SC-01": "Discover the bubble"},
        "scene_conflicts": {"SC-01": "The bubble keeps moving away"},
        "action_reaction_beats": {"SC-01": [{"character": "Child", "action": "Reaches out", "reaction": "Bubble floats higher"}]},
        "dialogue": [{"scene_id": "SC-01", "character": "Child", "line": "What is that?"}],
        "voiceover": None,
        "stage_directions": {"SC-01": "Keep the action playful and readable."},
        "comedy_and_visual_gags": [],
        "transitions": [],
        "sound_events": [{"scene_id": "SC-01", "event": "Soft bubble pop"}],
        "music_events": [{"scene_id": "SC-01", "event": "Curious musical motif"}],
        "scene_timing_review": {"scene_durations_seconds": {"SC-01": 12.0}, "total_duration_seconds": 12.0, "reviewer": "editor", "notes": "Timing fits the beat"},
        "dialogue_naturalness_review": {"result": "pass", "reviewer": "writer", "notes": "Natural speech"},
        "pronunciation_review": {"result": "pass", "reviewer": "voice director", "notes": "Easy to say aloud"},
        "action_logic_review": {"result": "pass", "reviewer": "script editor", "notes": "Actions are motivated"},
        "dramatic_effectiveness_review": {"result": "pass", "reviewer": "director", "notes": "Scene advances story"},
        "character_voice_review": {"result": "pass", "reviewer": "writer", "notes": "Voice matches character"},
        "age_suitability_review": {"result": "pass", "reviewer": "educator", "notes": "Suitable for audience"},
        "editorial_changes": [{"change_id": "ED-1", "description": "Shortened the opening line"}],
        "versions": [{"version_id": "SCRIPT-v1", "revision": "1", "change_summary": "First approved draft candidate"}],
        "approval": {"approved": False, "approver": "producer", "decision_id": "SCRIPT-125"},
    }

class Stage05ScriptTests(unittest.TestCase):
    def test_complete_package_waits_for_human_approval(self):
        result = build_script_package(valid_payload(), story_package_sha256="a" * 64)
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(len(result["sha256"]), 64)
        self.assertEqual(result["source_items"], list(range(99, 126)))

    def test_approval_requires_all_reviews(self):
        payload = valid_payload()
        payload["approval"]["approved"] = True
        payload["character_voice_review"]["result"] = "revise"
        self.assertTrue(any(x["code"] in {"REVIEW_NOT_PASSED", "APPROVAL_WITH_FAILED_REVIEWS"}
                            for x in validate_script_inputs(payload)))

    def test_unknown_scene_reference_is_rejected(self):
        payload = valid_payload()
        payload["dialogue"][0]["scene_id"] = "SC-404"
        self.assertTrue(any(x["code"] == "UNKNOWN_SCENE_REFERENCE" for x in validate_script_inputs(payload)))

    def test_scene_duration_total_must_match(self):
        payload = valid_payload()
        payload["scene_timing_review"]["total_duration_seconds"] = 20
        self.assertTrue(any(x["code"] == "TOTAL_DURATION_MISMATCH" for x in validate_script_inputs(payload)))

    def test_duplicate_scene_ids_are_rejected(self):
        payload = valid_payload()
        payload["scenes"].append(dict(payload["scenes"][0]))
        self.assertTrue(any(x["code"] == "DUPLICATE_SCENE_ID" for x in validate_script_inputs(payload)))

    def test_invalid_upstream_hash_blocks_package(self):
        result = build_script_package(valid_payload(), story_package_sha256="not-a-hash")
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_EVIDENCE" for x in result["validation_issues"]))

if __name__ == "__main__":
    unittest.main()
