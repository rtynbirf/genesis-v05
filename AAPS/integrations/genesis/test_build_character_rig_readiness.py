"""Tests: flat character model sheets must never be treated as animation rigs."""
import json
import tempfile
import unittest
from pathlib import Path
import build_character_rig_readiness as rig

class RigReadinessTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        root=Path(self.tmp.name)
        rig.ROOT=root
        rig.MODEL=root/"model-sheets"
        rig.RIG_SOURCE=root/"rig-source"
        rig.OUT=root/"rigs"
        rig.MODEL.mkdir()
        for character in rig.CHARACTERS:
            (rig.MODEL/f"MS_{character.upper()}_v1.png").write_bytes(b"model-sheet-reference")
    def tearDown(self):
        self.tmp.cleanup()
    def test_flat_sheets_are_not_rigs_and_report_missing_layers(self):
        report=rig.build()
        self.assertEqual(report["status"],"BLOCKED")
        self.assertEqual(len(report["characters"]),5)
        for character in report["characters"]:
            self.assertFalse(character["model_sheet_is_rig_source"])
            self.assertEqual(character["rig_status"],"BLOCKED_MISSING_LAYERED_ART")
            self.assertEqual(set(character["missing_layers"]),set(rig.REQUIRED_LAYERS))
    def test_complete_cutout_set_unlocks_rig_build_readiness(self):
        for character in rig.CHARACTERS:
            folder=rig.RIG_SOURCE/character
            folder.mkdir(parents=True)
            for layer in rig.REQUIRED_LAYERS:
                (folder/f"{layer}.png").write_bytes(b"transparent-layer")
        report=rig.build()
        self.assertEqual(report["status"],"READY_FOR_RIG_BUILD")
        self.assertTrue(all(not x["missing_layers"] for x in report["characters"]))
    def test_report_is_machine_readable_and_deterministic(self):
        first=rig.build()
        payload=json.loads((rig.OUT/"rig_readiness.json").read_text(encoding="utf-8"))
        second=rig.build()
        self.assertEqual(payload,first)
        self.assertEqual(first,second)

if __name__=="__main__":
    unittest.main()
