import unittest

from GENESIS.production.stages.stage_03_concept_package import (
    build_concept_package, validate_concept_inputs,
)

def valid_payload():
    variants = [
        {"concept_id": "C-A", "title": "The Curious Cell", "premise": "A child explores a living cell."},
        {"concept_id": "C-B", "title": "The Tiny Universe", "premise": "A journey through microscopic worlds."},
    ]
    evaluations = [
        {"concept_id": "C-A", "originality": 4, "expressiveness": 5, "feasibility": 4, "potential": 4, "rationale": "Strong visual metaphor."},
        {"concept_id": "C-B", "originality": 5, "expressiveness": 4, "feasibility": 3, "potential": 5, "rationale": "High expansion potential."},
    ]
    return {
        "initial_ideas": ["A cell as a city", "A microscopic expedition"],
        "central_idea": "Life is an organized system.",
        "creative_premise": "A curious journey reveals the cell as a living world.",
        "main_theme": "Interdependence",
        "core_message": "Small parts cooperate to sustain life.",
        "central_conflict": "The cell must restore balance.",
        "differentiator": "Scientific accuracy through a playful visual metaphor.",
        "logline": "A curious child discovers how a cell works as a tiny living city.",
        "synopsis": "A short educational adventure through the structures of a cell.",
        "concept_variants": variants, "evaluations": evaluations,
        "audience_fit": {"age_range": "6-9", "evidence": "Stage 02 audience research"},
        "dramatic_potential": {"conflict": "loss of balance", "stakes": "cell function"},
        "visual_potential": {"visual_metaphor": "living city", "set_pieces": ["membrane", "nucleus"]},
        "animation_scene_potential": {"actions": ["transport", "division"], "complexity": "moderate"},
        "franchise_potential": {"applicability": "not_applicable", "reason": "Standalone short film"},
        "selected_concept_id": "C-A",
        "package_metadata": {"package_id": "CONCEPT-001", "version": "1.0.0"},
        "approval": {"approved": False, "approver": "producer", "decision_id": "DEC-69"},
    }

class Stage03ConceptTests(unittest.TestCase):
    def test_candidate_package_waits_for_human_approval(self):
        result = build_concept_package(valid_payload(), research_package_sha256="b" * 64)
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(len(result["sha256"]), 64)

    def test_approval_unlocks_story_development(self):
        payload = valid_payload()
        payload["approval"]["approved"] = True
        result = build_concept_package(payload, research_package_sha256="b" * 64)
        self.assertEqual(result["status"], "APPROVED_FOR_STORY_DEVELOPMENT")

    def test_all_variants_need_evaluations(self):
        payload = valid_payload()
        payload["evaluations"].pop()
        issues = validate_concept_inputs(payload)
        self.assertTrue(any(x["code"] == "EVALUATION_COVERAGE" for x in issues))

    def test_selection_must_reference_existing_variant(self):
        payload = valid_payload()
        payload["selected_concept_id"] = "UNKNOWN"
        issues = validate_concept_inputs(payload)
        self.assertTrue(any(x["code"] == "UNKNOWN_CONCEPT" for x in issues))

    def test_approval_cannot_precede_selection(self):
        payload = valid_payload()
        payload["selected_concept_id"] = ""
        payload["approval"]["approved"] = True
        issues = validate_concept_inputs(payload)
        self.assertTrue(any(x["code"] == "APPROVAL_WITHOUT_SELECTION" for x in issues))

if __name__ == "__main__":
    unittest.main()
