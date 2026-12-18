"""Regression tests for EP002's source-owned visual-reference integration."""
import unittest
import build_ep002_animatic as renderer

class CharacterReferenceTests(unittest.TestCase):
    def test_every_scene_has_declared_cast(self):
        self.assertEqual(set(renderer.SCENE_CAST), set(range(1, len(renderer.SCENES) + 1)))

    def test_all_cast_members_have_source_model_sheets(self):
        for scene, cast in renderer.SCENE_CAST.items():
            for character in cast:
                candidates = (
                    renderer.MODEL / f"MS_{character.upper()}_v1.png",
                    renderer.BASE / "characters" / character / f"{character}_model_sheet_v001.png",
                )
                self.assertTrue(any(path.is_file() for path in candidates),
                    f"scene {scene}: missing model sheet for {character}")

    def test_model_reference_composition_uses_only_declared_cast(self):
        self.assertEqual(renderer.SCENE_CAST[1], ("tim", "mira"))
        self.assertIn("beep", renderer.SCENE_CAST[4])

if __name__ == "__main__":
    unittest.main()
