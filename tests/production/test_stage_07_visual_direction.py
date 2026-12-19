import unittest

from GENESIS.production.stages.stage_07_visual_direction import build_visual_direction_package, validate_visual_direction_inputs

def artifact(artifact_id):
    return {"artifact_id": artifact_id, "uri": "artifacts/" + artifact_id, "description": artifact_id, "version": "1.0"}

def valid_payload():
    return {
        "directorial_vision": "A warm, curious visual journey led by clear character acting.",
        "narrative_character": "Playful, intimate and understandable without dense exposition.",
        "visual_dramaturgy": "Composition and light guide attention through each story beat.",
        "visual_metaphor": "Curiosity turns invisible physical processes into visible playful worlds.",
        "art_direction": "Stylized tactile forms with readable silhouettes.",
        "composition_principles": ["One dominant focal point", "Readable silhouettes"],
        "visual_hierarchy": ["Character action", "Story-critical object", "Background detail"],
        "color_principles": {"palette": "Warm character colors against calm cool environments", "contrast": "Reserve strongest contrast for story focus"},
        "lighting_concept": {"key": "Soft directional key", "mood": "Warm and inviting"},
        "visual_rhythm": {"principle": "Alternate calm holds and energetic movement", "variation": "Change scale at story beats"},
        "camera_language": {"movement": "Motivated, restrained moves", "framing": "Favor clear action readability"},
        "character_motion_language": {"principle": "Silhouette-first readable poses", "timing": "Anticipation before action"},
        "spatial_language": {"depth": "Clear foreground, action plane and background", "continuity": "Maintain screen direction"},
        "realism_stylization": {"level": "Stylized physical plausibility", "rule": "Exaggerate for clarity without breaking established rules"},
        "visual_expression_principles": ["Readable posing", "Purposeful negative space"],
        "visual_reference_sets": [{"set_id": "REF-01", "purpose": "Lighting and material direction",
                                  "references": [{"source_uri": "https://example.org/ref", "creator": "Studio", "license_status": "cleared"}]}],
        "style_frames": [artifact("SF-01")],
        "moodboard": artifact("MB-01"),
        "look_development_guide": artifact("LD-01"),
        "visual_direction_bible": artifact("VDB-01"),
        "approval": {"approved": False, "approver": "director", "decision_id": "DIR-170"},
    }

class Stage07VisualDirectionTests(unittest.TestCase):
    def test_complete_package_waits_for_human_approval(self):
        result = build_visual_direction_package(valid_payload(), breakdown_package_sha256="c" * 64)
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(result["source_items"], list(range(150, 171)))
        self.assertEqual(len(result["sha256"]), 64)

    def test_approval_requires_all_visual_artifacts(self):
        payload = valid_payload()
        payload["approval"]["approved"] = True
        payload.pop("visual_direction_bible")
        self.assertTrue(any(x["code"] == "APPROVAL_WITHOUT_ARTIFACTS" for x in validate_visual_direction_inputs(payload)))

    def test_reference_provenance_is_required(self):
        payload = valid_payload()
        payload["visual_reference_sets"][0]["references"][0].pop("creator")
        self.assertTrue(any(x["code"] == "INVALID" and x.source_number == 165 for x in validate_visual_direction_inputs(payload)))

    def test_invalid_upstream_hash_blocks_package(self):
        result = build_visual_direction_package(valid_payload(), breakdown_package_sha256="invalid")
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_EVIDENCE" for x in result["validation_issues"]))

if __name__ == "__main__":
    unittest.main()
