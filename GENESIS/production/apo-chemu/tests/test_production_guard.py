# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from production_guard import ensure_production_active


class ProductionGuardTests(unittest.TestCase):
    def write_state(self, directory, value):
        path = Path(directory) / "pipeline.json"
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def test_explicit_active_allows_engine(self):
        with tempfile.TemporaryDirectory() as d:
            ensure_production_active(self.write_state(d, {"project_status": "ACTIVE"}))

    def test_paused_blocks_engine(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write_state(d, {"project_status": "PAUSED"})
            with self.assertRaisesRegex(RuntimeError, "PAUSED"):
                ensure_production_active(path)

    def test_missing_status_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write_state(d, {"products": {}})
            with self.assertRaisesRegex(RuntimeError, "None"):
                ensure_production_active(path)

    def test_invalid_json_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "pipeline.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "cannot be verified"):
                ensure_production_active(path)

    def test_missing_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(RuntimeError, "missing"):
                ensure_production_active(Path(d) / "absent.json")


if __name__ == "__main__":
    unittest.main()
