import json
import tempfile
import unittest
from pathlib import Path

from AAPS.integrations.genesis_project.adapter import (
    SourceVersionMismatch,
    git_blob_sha,
    inspect_project,
)


class GenesisProjectAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = self.root / "GENESIS" / "production" / "apo-chemu"
        self.project.mkdir(parents=True)
        self.artifact = self.project / "episode.md"
        self.artifact.write_text("verified source artifact\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self, gates):
        payload = {
            "schema": "genesis-production-pipeline",
            "version": "test",
            "updated": "2026-12-17",
            "products": {"pilot-001": {"title": "Pilot", "gates": gates}},
        }
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        (self.project / "PRODUCTION_PIPELINE.json").write_bytes(raw)
        return git_blob_sha(raw)

    def test_reads_gate_state_and_evidence_without_mutation(self):
        before = self.artifact.read_bytes()
        pin = self.write_manifest({
            "G0": {"status": "PASS", "signoff": None, "evidence": ["episode.md"]},
            "G1": {"status": "BLOCKED", "signoff": "Reviewer", "evidence": []},
        })
        result = inspect_project(self.root, expected_blob_sha=pin)
        product = result["products"][0]
        self.assertTrue(result["read_only"])
        self.assertEqual(product["gates"][0]["status"], "PASS")
        self.assertEqual(product["gates"][0]["signoff_state"], "NOT_RECORDED")
        self.assertEqual(product["gates"][0]["evidence"][0]["state"], "PRESENT")
        self.assertEqual(product["gates"][1]["signoff_state"], "RECORDED")
        self.assertEqual(self.artifact.read_bytes(), before)

    def test_missing_gate_is_unknown_not_pass(self):
        pin = self.write_manifest({})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["status"], "UNKNOWN")

    def test_malformed_gate_record_is_invalid_not_unknown(self):
        pin = self.write_manifest({"G0": "PASS"})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["status"], "INVALID")

    def test_malformed_gate_map_is_rejected(self):
        payload = {"schema": "genesis-production-pipeline", "version": "test",
                   "products": {"pilot": {"gates": []}}}
        raw = json.dumps(payload).encode("utf-8")
        (self.project / "PRODUCTION_PIPELINE.json").write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "gates must be an object"):
            inspect_project(self.root, expected_blob_sha=git_blob_sha(raw))

    def test_missing_evidence_is_not_counted_as_present(self):
        pin = self.write_manifest({"G0": {"status": "PASS", "evidence": ["missing.md"]}})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["evidence"][0]["state"], "MISSING")

    def test_path_escape_is_rejected(self):
        pin = self.write_manifest({"G0": {"status": "PASS", "evidence": ["../../../../outside.txt"]}})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["evidence"][0]["state"], "UNSAFE_PATH")

    def test_empty_evidence_is_not_present(self):
        (self.project / "empty.md").write_bytes(b"")
        pin = self.write_manifest({"G0": {"status": "PASS", "evidence": ["empty.md"]}})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["evidence"][0]["state"], "EMPTY")

    def test_malformed_gate_status_is_invalid_not_crash(self):
        pin = self.write_manifest({"G0": {"status": ["PASS"], "evidence": []}})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["status"], "INVALID")

    def test_malformed_signoff_is_invalid(self):
        pin = self.write_manifest({"G0": {"status": "PASS", "signoff": 7, "evidence": []}})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["signoff_state"], "INVALID")

    def test_source_drift_fails_closed(self):
        pin = self.write_manifest({})
        with self.assertRaises(SourceVersionMismatch):
            inspect_project(self.root, expected_blob_sha="0" * 40)

    def test_invalid_gate_state_is_not_normalized_to_pass(self):
        pin = self.write_manifest({"G0": {"status": "DONE", "evidence": []}})
        result = inspect_project(self.root, expected_blob_sha=pin)
        self.assertEqual(result["products"][0]["gates"][0]["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
