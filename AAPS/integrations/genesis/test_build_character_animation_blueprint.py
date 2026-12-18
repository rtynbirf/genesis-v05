"""Validate deterministic EP002 animation blueprint contracts."""
import json
import tempfile
import unittest
from pathlib import Path
import build_character_animation_blueprint as blueprint

class AnimationBlueprintTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.old_out=blueprint.OUT
  self.old_source=blueprint.RIG_SOURCE
  root=Path(self.tmp.name)
  blueprint.OUT=root/"animation"
  blueprint.RIG_SOURCE=root/"rig-source"
 def tearDown(self):
  blueprint.OUT=self.old_out
  blueprint.RIG_SOURCE=self.old_source
  self.tmp.cleanup()
 def test_blueprint_covers_all_characters_and_scenes(self):
  report=blueprint.build()
  self.assertEqual(len(report["characters"]),5)
  self.assertEqual([x["scene"] for x in report["shot_requirements"]],list(range(1,9)))
  self.assertIn("M_B_P",report["lip_sync"]["phoneme_set"])
  self.assertIn("walk",report["characters"][0]["animation_clips"])
  self.assertTrue(all(x["status"]=="BLUEPRINT_ONLY_AWAITING_LAYERED_ART" for x in report["characters"]))
 def test_layered_art_unlocks_engine_import_status(self):
  for character in blueprint.CHARACTERS:
   folder=blueprint.RIG_SOURCE/character
   folder.mkdir(parents=True)
   for layer in blueprint.REQUIRED_LAYERS:
    (folder/f"{layer}.png").write_bytes(b"rgba")
  report=blueprint.build()
  self.assertTrue(all(x["status"]=="READY_FOR_ENGINE_IMPORT" for x in report["characters"]))
 def test_json_is_deterministic(self):
  first=blueprint.build()
  saved=json.loads((blueprint.OUT/"ep002_character_animation_blueprint.json").read_text())
  second=blueprint.build()
  self.assertEqual(saved,first)
  self.assertEqual(first,second)

if __name__=="__main__":unittest.main()
