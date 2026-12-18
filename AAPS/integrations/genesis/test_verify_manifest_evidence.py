import json
import tempfile
import unittest
from pathlib import Path

from verify_manifest_evidence import audit


def manifest(refs):
    return {
        "schema": "genesis-production-pipeline",
        "products": {
            "p1": {"gates": {
                f"G{i}": {"evidence": refs if i == 0 else []}
                for i in range(8)
            }}
        },
    }


class EvidenceAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.base = self.root / "GENESIS" / "production" / "apo-chemu"
        self.base.mkdir(parents=True)
        (self.base / "proof.md").write_text("approved evidence\n", encoding="utf-8")
        self.manifest = self.base / "PRODUCTION_PIPELINE.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write_manifest(self, data):
        self.manifest.write_text(json.dumps(data), encoding="utf-8")

    def test_hashes_present_evidence_and_preserves_gate_provenance(self):
        self.write_manifest(manifest(["proof.md"]))
        report = audit(self.manifest, self.root)
        self.assertEqual(report["summary"]["references_checked"], 1)
        self.assertEqual(report["summary"]["missing_or_empty"], 0)
        ref = report["references"][0]
        self.assertEqual(ref["gate_id"], "G0")
        self.assertEqual(len(ref["sha256"]), 64)
        self.assertTrue(report["policy"]["human_signoff_not_inferred"])

    def test_reports_missing_file(self):
        self.write_manifest(manifest(["absent.md"]))
        report = audit(self.manifest, self.root)
        self.assertEqual(report["summary"]["missing_or_empty"], 1)
        self.assertFalse(report["references"][0]["exists"])

    def test_rejects_path_traversal(self):
        self.write_manifest(manifest(["../../../../outside.txt"]))
        with self.assertRaises(ValueError):
            audit(self.manifest, self.root)

    def test_rejects_missing_gate(self):
        data = manifest([])
        del data["products"]["p1"]["gates"]["G7"]
        self.write_manifest(data)
        with self.assertRaises(ValueError):
            audit(self.manifest, self.root)

    def test_rejects_non_object_manifest_root(self):
        self.manifest.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "root must be an object"):
            audit(self.manifest, self.root)

    def test_rejects_non_string_product_ids(self):
        data = manifest([])
        data["products"] = {"p1": data["products"]["p1"], 7: data["products"]["p1"]}
        self.write_manifest(data)
        with self.assertRaisesRegex(ValueError, "product IDs must be non-empty strings"):
            audit(self.manifest, self.root)

    def test_rejects_blank_product_ids(self):
        data = manifest([])
        data["products"] = {" ": data["products"]["p1"]}
        self.write_manifest(data)
        with self.assertRaisesRegex(ValueError, "product IDs must be non-empty strings"):
            audit(self.manifest, self.root)

    def test_rejects_manifest_outside_root(self):
        with tempfile.TemporaryDirectory() as outside:
            foreign = Path(outside) / "pipeline.json"
            foreign.write_text(json.dumps(manifest([])), encoding="utf-8")
            with self.assertRaises(ValueError):
                audit(foreign, self.root)


if __name__ == "__main__":
    unittest.main()
