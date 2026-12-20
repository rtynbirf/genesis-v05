import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from build_genesis_gate_planning_input import build_input


class GatePlanningInputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot.json"
        self.manifest = self.root / "manifest.json"
        self.contract = self.root / "gates.md"
        self.manifest.write_text(json.dumps({
            "schema": "genesis-production-pipeline",
            "products": {"demo": {"gates": {
                f"G{i}": {"status": "PASS" if i < 6 else ("BLOCKED" if i == 6 else "NOT_STARTED")}
                for i in range(8)
            }}}
        }), encoding="utf-8")
        self.contract.write_text("Порядок ворот последовательный; G0-G7.", encoding="utf-8")
        manifest_sha = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
        self.snapshot.write_text(json.dumps({
            "schema": "aaps.genesis-integration-snapshot",
            "mode": "read_only",
            "source": {"manifest_sha256": manifest_sha, "manifest_path": "manifest.json", "ref": "test-sha"}
        }), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_builds_hash_bound_explicit_gate_chain_and_preserves_states(self):
        result = build_input(self.snapshot, self.manifest, self.contract, product_id="demo")
        self.assertEqual(len(result["graph"]["tasks"]), 8)
        self.assertEqual(len(result["graph"]["dependencies"]), 7)
        self.assertEqual(result["task_states"][6]["source_status"], "BLOCKED")
        self.assertEqual(result["task_states"][7]["source_status"], "NOT_STARTED")
        self.assertTrue(result["authority"]["no_durations_invented"])
        self.assertTrue(result["authority"]["no_task_execution"])

    def test_rejects_snapshot_manifest_mismatch(self):
        self.snapshot.write_text(self.snapshot.read_text().replace("manifest.json", "other.json"))
        with self.assertRaisesRegex(ValueError, "exact supplied"):
            build_input(self.snapshot, self.manifest, self.contract, product_id="demo")

    def test_rejects_missing_gate(self):
        data = json.loads(self.manifest.read_text())
        del data["products"]["demo"]["gates"]["G7"]
        self.manifest.write_text(json.dumps(data))
        snapshot = json.loads(self.snapshot.read_text())
        snapshot["source"]["manifest_sha256"] = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
        self.snapshot.write_text(json.dumps(snapshot))
        with self.assertRaisesRegex(ValueError, "exactly G0-G7"):
            build_input(self.snapshot, self.manifest, self.contract, product_id="demo")

    def test_rejects_unproven_gate_order(self):
        self.contract.write_text("Gate statuses only; order unknown.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "sequential G0-G7"):
            build_input(self.snapshot, self.manifest, self.contract, product_id="demo")


if __name__ == "__main__":
    unittest.main()
