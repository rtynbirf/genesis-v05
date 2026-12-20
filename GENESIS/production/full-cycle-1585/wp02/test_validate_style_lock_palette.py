import copy
import json
import unittest
from pathlib import Path

from validate_style_lock_palette import audit_palette

HERE = Path(__file__).parent


class StyleLockPaletteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board = json.loads(
            (HERE / "data/evidence/style_lock_board_v0.5.json").read_text(encoding="utf-8")
        )

    def test_current_style_lock_board_passes(self):
        result = audit_palette(self.board)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(12, result["palette_count"])
        self.assertEqual(10, result["artifacts_checked"])
        self.assertEqual([], result["unexpected"])
        self.assertEqual([], result["malformed"])

    def test_unapproved_color_fails_closed(self):
        board = copy.deepcopy(self.board)
        board["artifacts"][0]["key_features"].append("unauthorized test color #FF00FF")
        result = audit_palette(board)
        self.assertFalse(result["ok"])
        self.assertIn({"artifact": "SL-01", "color": "#FF00FF"}, result["unexpected"])

    def test_missing_base_color_fails(self):
        board = copy.deepcopy(self.board)
        palette = next(a for a in board["artifacts"] if a["id"] == "SL-07")
        line = next(i for i, f in enumerate(palette["key_features"]) if f.startswith("12 цветов:"))
        palette["key_features"][line] = palette["key_features"][line].replace("#7EC8F2", "", 1)
        result = audit_palette(board)
        self.assertFalse(result["ok"])
        self.assertTrue(any("exactly 12" in error for error in result["errors"]))

    def test_malformed_hex_fails(self):
        board = copy.deepcopy(self.board)
        board["artifacts"][0]["key_features"].append("bad color #12AB")
        result = audit_palette(board)
        self.assertFalse(result["ok"])
        self.assertIn({"artifact": "SL-01", "color": "#12AB"}, result["malformed"])


if __name__ == "__main__":
    unittest.main()
