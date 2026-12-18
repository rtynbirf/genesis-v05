import json
import unittest
from pathlib import Path
from validate_source_position_registry import validate_records

ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / "AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt").read_text(encoding="utf-8")
RECORDS = [json.loads(x) for x in (ROOT / "AAPS/source/production_position_registry.v0.1.0.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
MANIFEST = json.loads((ROOT / "AAPS/source/production_position_registry.v0.1.0.manifest.json").read_text(encoding="utf-8"))

class SourcePositionRegistryTests(unittest.TestCase):
    def test_complete_registry_matches_source(self):
        self.assertEqual(validate_records(SOURCE, RECORDS, MANIFEST), [])

    def test_missing_position_fails(self):
        self.assertTrue(any("expected 1585" in e or "contiguous" in e for e in validate_records(SOURCE, RECORDS[:-1], MANIFEST)))

    def test_reordered_positions_fail(self):
        changed = list(RECORDS)
        changed[0], changed[1] = changed[1], changed[0]
        self.assertTrue(any("contiguous" in e for e in validate_records(SOURCE, changed, MANIFEST)))

    def test_duplicate_position_id_fails(self):
        changed = json.loads(json.dumps(RECORDS))
        changed[1]["position_id"] = changed[0]["position_id"]
        self.assertTrue(any("unique" in e for e in validate_records(SOURCE, changed, MANIFEST)))

    def test_modified_source_text_fails(self):
        changed = json.loads(json.dumps(RECORDS))
        changed[0]["source_text"] = "silently altered"
        self.assertTrue(any("source text/line mismatch" in e for e in validate_records(SOURCE, changed, MANIFEST)))

    def test_silent_adoption_fails(self):
        changed = json.loads(json.dumps(RECORDS))
        changed[0]["assessment_status"] = "ACCEPTED"
        self.assertTrue(any("must not silently assess" in e for e in validate_records(SOURCE, changed, MANIFEST)))

    def test_manifest_hash_mismatch_fails(self):
        changed = json.loads(json.dumps(MANIFEST))
        changed["source"]["sha256"] = "0" * 64
        self.assertTrue(any("SHA-256" in e for e in validate_records(SOURCE, RECORDS, changed)))

if __name__ == "__main__":
    unittest.main()
