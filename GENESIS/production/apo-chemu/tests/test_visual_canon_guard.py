# -*- coding: utf-8 -*-
import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "validate_pipeline.py"
SPEC = importlib.util.spec_from_file_location("validate_pipeline", MODULE_PATH)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class VisualCanonGuard(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original_root = validator.ROOT
        validator.ROOT = Path(self.temp.name)

    def tearDown(self):
        validator.ROOT = self.original_root
        self.temp.cleanup()

    def authority(self, status):
        (validator.ROOT / "VISUAL_CANON_AUTHORITY.md").write_text(
            f"Status: {status}\n", encoding="utf-8"
        )

    def test_missing_authority_fails_closed_as_release_blocker(self):
        blockers = validator.validate_visual_authority({
            "apo-chemu-001": {"gates": {"G3": {"status": "PASS"}}}
        })
        self.assertEqual(len(blockers), 1)
        self.assertIn("не подтверждён", blockers[0])

    def test_owner_decision_required_blocks_existing_g3_pass(self):
        self.authority("OWNER_DECISION_REQUIRED")
        blockers = validator.validate_visual_authority({
            "apo-chemu-001": {"gates": {"G3": {"status": "PASS"}}}
        })
        self.assertEqual(len(blockers), 1)
        self.assertIn("релиз заблокирован", blockers[0])

    def test_owner_decision_required_does_not_invent_g3_pass(self):
        self.authority("OWNER_DECISION_REQUIRED")
        blockers = validator.validate_visual_authority({
            "apo-chemu-001": {"gates": {"G3": {"status": "BLOCKED"}}}
        })
        self.assertEqual(blockers, [])

    def test_resolved_authority_does_not_block(self):
        self.authority("OWNER_DECISION_RECORDED")
        blockers = validator.validate_visual_authority({
            "apo-chemu-001": {"gates": {"G3": {"status": "PASS"}}}
        })
        self.assertEqual(blockers, [])

    def test_all_products_are_checked(self):
        self.authority("OWNER_DECISION_REQUIRED")
        blockers = validator.validate_visual_authority({
            "apo-chemu-001": {"gates": {"G3": {"status": "PASS"}}},
            "apo-chemu-002": {"gates": {"G3": {"status": "PASS"}}},
        })
        self.assertEqual(len(blockers), 2)


if __name__ == "__main__":
    unittest.main()
