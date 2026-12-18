import json
import tempfile
import unittest
from pathlib import Path

from build_aaps_snapshot import build_snapshot


class SnapshotIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.base = self.root / "GENESIS" / "production" / "apo-chemu"
        self.base.mkdir(parents=True)
        (self.base / "proof.md").write_text("source proof\n", encoding="utf-8")
        self.manifest = self.base / "PRODUCTION_PIPELINE.json"
        gates = {
            f"G{i}": {
                "status": "PASS" if i == 0 else "NOT_STARTED",
                "evidence": ["proof.md"] if i == 0 else [],
                "signoff": None,
            }
            for i in range(8)
        }
        self.manifest.write_text(json.dumps({
            "schema": "genesis-production-pipeline",
            "version": "test",
            "products": {"ep001": {"title": "Pilot", "gates": gates}},
        }), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_builds_joined_read_only_snapshot(self):
        result = build_snapshot(self.manifest, self.root, source_ref="test-sha")
        self.assertEqual(result["schema"], "aaps.genesis-integration-snapshot")
        self.assertEqual(result["derived_summary"]["products"], 1)
        self.assertEqual(result["derived_summary"]["gate_records"], 8)
        self.assertEqual(result["derived_summary"]["evidence_references"], 1)
        self.assertEqual(result["derived_summary"]["missing_or_empty_evidence"], 0)
        self.assertTrue(result["authority"]["human_signoff_not_inferred"])
        self.assertIsNone(result["observation"]["products"][0]["gates"][0]["human_signoff"])

    def test_rejects_manifest_outside_repository(self):
        with tempfile.TemporaryDirectory() as outside:
            foreign = Path(outside) / "pipeline.json"
            foreign.write_text(self.manifest.read_text(), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_snapshot(foreign, self.root, source_ref="test-sha")


if __name__ == "__main__":
    unittest.main()
