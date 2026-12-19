import unittest

from GENESIS.production.stages.stage_04_story_package import build_story_package, validate_story_inputs

def valid_payload():
    events = [
        {"event_id": "EV-1", "sequence": 1, "description": "The hero discovers the imbalance.", "consequence": "A journey begins."},
        {"event_id": "EV-2", "sequence": 2, "description": "The hero faces resistance.", "consequence": "The stakes rise."},
        {"event_id": "EV-3", "sequence": 3, "description": "The hero makes a difficult choice.", "consequence": "The system is restored."},
    ]
    return {
        "story_structure": {"mode": "three_act"},
        "dramatic_beats": {"beginning": "Discovery", "development": "Obstacles", "climax": "Difficult choice", "ending": "Resolution"},
        "dramatic_conflict": "The hero must restore balance despite resistance.",
        "causal_chain": [{"event_id": "EV-1", "cause": "An imbalance appears", "effect": "The hero starts investigating"}],
        "main_plot": [{"plot_id": "PLOT-A", "description": "Restore balance", "event_ids": ["EV-1", "EV-2", "EV-3"]}],
        "subplot_lines": [],
        "key_events": events,
        "turning_points": ["EV-2"], "dramatic_reversals": ["EV-3"],
        "stakes_and_consequences": {"stakes": "Loss of balance", "consequences": "The world cannot function"},
        "emotional_arc": {"start_state": "curiosity", "change": "confidence", "end_state": "wonder"},
        "character_emotional_arcs": {"hero": {"starting_state": "uncertain", "change": "learns cooperation", "ending_state": "confident"}},
        "character_development_arcs": {"hero": {"starting_state": "self-reliant", "change": "accepts help", "ending_state": "collaborative"}},
        "character_motivations": {"hero": "Understand the mystery"},
        "character_goals_obstacles": {"hero": {"goal": "Restore balance", "obstacle": "Incomplete knowledge"}},
        "character_relationships": [{"character_a": "hero", "character_b": "mentor", "dynamic": "trust develops"}],
        "emotional_moments": [{"type": "comedy", "description": "A harmless visual misunderstanding"}],
        "visual_gags": ["A tiny character struggles with an oversized lever"],
        "narrative_pacing": {"opening": "brisk", "middle": "measured", "climax": "fast"},
        "tension_and_pauses": [{"event_id": "EV-1", "tension": "low", "pause_seconds": 1.5}],
        "logic_review": {"result": "pass", "reviewer": "reviewer", "notes": "Causal chain holds"},
        "continuity_review": {"result": "pass", "reviewer": "reviewer", "notes": "No continuity breaks"},
        "clarity_review": {"result": "pass", "reviewer": "reviewer", "notes": "Clear without exposition overload"},
        "age_suitability_review": {"result": "pass", "reviewer": "reviewer", "notes": "Age appropriate"},
        "contradiction_review": {"result": "pass", "reviewer": "reviewer", "notes": "No contradictions"},
        "story_outline": "Beginning, obstacles, choice, resolution.",
        "treatment": "A complete prose treatment of the story.",
        "story_bible": {"world": "A coherent educational world", "characters": ["hero", "mentor"]},
        "approval": {"approved": False, "approver": "producer", "decision_id": "STORY-98"},
    }

class Stage04StoryTests(unittest.TestCase):
    def test_valid_story_package_waits_for_approval(self):
        result = build_story_package(valid_payload(), concept_package_sha256="c" * 64)
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(len(result["sha256"]), 64)

    def test_approval_only_after_all_reviews_pass(self):
        payload = valid_payload()
        payload["approval"]["approved"] = True
        result = build_story_package(payload, concept_package_sha256="c" * 64)
        self.assertEqual(result["status"], "APPROVED_FOR_SCRIPT_DEVELOPMENT")

    def test_unknown_turning_point_is_rejected(self):
        payload = valid_payload()
        payload["turning_points"] = ["NOT-AN-EVENT"]
        issues = validate_story_inputs(payload)
        self.assertTrue(any(x["code"] == "UNKNOWN_EVENT_REFERENCE" for x in issues))

    def test_failed_age_review_blocks_approval(self):
        payload = valid_payload()
        payload["age_suitability_review"]["result"] = "revise"
        payload["approval"]["approved"] = True
        issues = validate_story_inputs(payload)
        self.assertTrue(any(x["code"] in {"REVIEW_NOT_PASSED", "APPROVAL_WITH_FAILED_REVIEWS"} for x in issues))

    def test_duplicate_event_sequence_is_rejected(self):
        payload = valid_payload()
        payload["key_events"][1]["sequence"] = 1
        issues = validate_story_inputs(payload)
        self.assertTrue(any(x["code"] == "DUPLICATE_SEQUENCE" for x in issues))

if __name__ == "__main__":
    unittest.main()
