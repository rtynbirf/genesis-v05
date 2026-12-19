import unittest

from GENESIS.production.stages.stage_08_character_package import build_character_package, validate_character_inputs

def artifact(artifact_id):
    return {"artifact_id": artifact_id, "uri": "artifacts/" + artifact_id, "description": artifact_id, "version": "1.0"}

def valid_payload():
    cid = "CHAR-01"
    character = [{"character_id": cid, "name": "Curious Child", "role": "protagonist"}]
    cmap = lambda value: {cid: value}
    amap = lambda prefix: {cid: artifact(prefix + "-01")}
    review = lambda: {cid: {"result": "pass", "reviewer": "character lead", "notes": "Approved"}}
    return {
        "main_characters": character, "supporting_characters": [], "background_characters": [],
        "biographies": cmap("A curious young explorer"),
        "age_physical_traits": cmap({"age_range": "child", "traits": ["curly hair"]}),
        "personalities": cmap("Curious and kind"), "temperaments": cmap("Energetic but thoughtful"),
        "habits_mannerisms": cmap(["Tilts head when thinking"]), "motivations": cmap("Understand the world"),
        "fears_weaknesses": cmap(["Uncertainty"]), "strengths": cmap(["Persistence"]),
        "behavior_signatures": cmap(["Looks closely before acting"]), "movement_character": cmap("Quick, light steps"),
        "body_language": cmap("Open posture"), "facial_expression_language": cmap("Highly readable brows and eyes"),
        "emotional_range": cmap(["wonder", "joy", "confusion", "relief"]), "silhouettes": cmap("Distinct round head and overalls"),
        "proportions": cmap("Stylized child proportions"), "anatomy_stylization": cmap("Simplified appealing anatomy"),
        "head_shapes": cmap("Rounded head"), "eyes": cmap("Large expressive eyes"),
        "facial_features": cmap("Small nose and clear mouth shapes"), "hairstyles": cmap("Short curls"),
        "clothing": cmap("Yellow shirt and blue overalls"), "footwear": cmap("Simple sneakers"),
        "accessories": cmap("Small explorer pouch"), "character_palettes": cmap(["yellow", "blue", "warm skin tones"]),
        "concept_art": amap("CONCEPT"), "turnarounds": amap("TURN"), "model_sheets": amap("MODEL"),
        "expression_sheets": amap("EXPR"), "pose_sheets": amap("POSE"), "gesture_sheets": amap("GEST"),
        "mouth_shape_sheets": amap("MOUTH"), "character_lineup": artifact("LINEUP"),
        "relationship_map": [],
        "character_identity_package": {"package_id": "IDENTITY-v1", "characters": {
            cid: {"immutable_features": ["character_id", "head silhouette", "eye spacing"],
                  "allowed_variations": ["facial expression", "pose", "lighting"]}}},
        "recognition_review": review(), "proportion_review": review(),
        "expression_review": review(), "animation_feasibility_review": review(),
        "approval": {"approved": False, "approver": "character director", "decision_id": "CHAR-212"},
    }

class Stage08CharacterTests(unittest.TestCase):
    def test_complete_package_waits_for_human_approval(self):
        result = build_character_package(valid_payload(), visual_direction_sha256="d" * 64)
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(result["source_items"], list(range(171, 213)))
        self.assertEqual(len(result["sha256"]), 64)

    def test_duplicate_character_ids_across_roles_rejected(self):
        payload = valid_payload()
        payload["supporting_characters"] = [dict(payload["main_characters"][0])]
        self.assertTrue(any(x["code"] == "DUPLICATE_CHARACTER_ID" for x in validate_character_inputs(payload)))

    def test_identity_package_must_cover_all_characters(self):
        payload = valid_payload()
        payload["character_identity_package"]["characters"] = {}
        self.assertTrue(any(x["code"] == "IDENTITY_COVERAGE_MISMATCH" for x in validate_character_inputs(payload)))

    def test_approval_blocked_by_failed_animation_review(self):
        payload = valid_payload()
        payload["approval"]["approved"] = True
        payload["animation_feasibility_review"]["CHAR-01"]["result"] = "revise"
        self.assertTrue(any(x["code"] in {"REVIEW_NOT_PASSED", "APPROVAL_WITH_FAILED_REVIEWS"}
                            for x in validate_character_inputs(payload)))

    def test_unknown_relationship_character_rejected(self):
        payload = valid_payload()
        payload["relationship_map"] = [{"character_a": "CHAR-01", "character_b": "CHAR-404", "relationship": "friend"}]
        self.assertTrue(any(x["code"] == "UNKNOWN_CHARACTER_REFERENCE" and x.source_number == 206
                            for x in validate_character_inputs(payload)))

    def test_invalid_upstream_hash_blocks_package(self):
        result = build_character_package(valid_payload(), visual_direction_sha256="bad")
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_EVIDENCE" for x in result["validation_issues"]))

if __name__ == "__main__":
    unittest.main()
