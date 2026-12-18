import copy
import json
import unittest
from pathlib import Path
from validate_source_position_assessment_ledger import validate

ROOT = Path(__file__).resolve().parents[2]
SOURCE = [json.loads(x) for x in (ROOT / "AAPS/source/production_position_registry.v0.1.0.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
MANIFEST = json.loads((ROOT / "AAPS/source/production_position_registry.v0.1.0.manifest.json").read_text(encoding="utf-8"))
SOURCE_TEXT = (ROOT / "AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt").read_bytes()
SOURCE_BYTES = (ROOT / "AAPS/source/production_position_registry.v0.1.0.jsonl").read_bytes()
LEDGER = [json.loads(x) for x in (ROOT / "AAPS/source/production_position_assessment_ledger.v0.1.0.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]

class SourcePositionAssessmentTests(unittest.TestCase):
    def test_baseline_valid(self):
        self.assertEqual(validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, LEDGER), [])

    def test_first_batch_covers_exactly_stage_one_positions(self):
        stage_one = [x for x in LEDGER if x["source_stage"] == 1]
        self.assertEqual(len(stage_one), 30)
        self.assertEqual([x["source_position_id"] for x in stage_one],
                         [f"SRC-POS-{i:04d}" for i in range(1, 31)])

    def test_rejects_unknown_source_position(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["source_position_id"] = "SRC-POS-9999"
        self.assertTrue(any("unknown source position" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_rejects_duplicate_assessment(self):
        changed = copy.deepcopy(LEDGER)
        changed[1]["source_position_id"] = changed[0]["source_position_id"]
        self.assertTrue(any("duplicate assessment" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_rejects_wrong_source_line(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["source_line"] += 1
        self.assertTrue(any("source_line does not match" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_rejects_invalid_disposition(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["disposition"] = "mandatory"
        self.assertTrue(any("invalid disposition" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_cannot_claim_implementation_or_authority(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["implementation_status"] = "IMPLEMENTED"
        self.assertTrue(any("cannot claim implementation" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))
        changed = copy.deepcopy(LEDGER)
        changed[0]["authority"] = "EXECUTION_AUTHORITY"
        self.assertTrue(any("authority boundary" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_related_positions_are_not_execution_edges(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["relationship_semantics"] = "SCHEDULING_EDGE"
        self.assertTrue(any("cannot imply execution/scheduling" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_requires_evidence(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["evidence_refs"] = []
        self.assertTrue(any("evidence_refs must be non-empty" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))


    def test_rejects_null_evidence_ref(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["evidence_refs"][0] = None
        self.assertTrue(any("evidence ref 1 must be an object" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))



    def test_stage_two_batch_covers_research_positions(self):
        stage_two = [x for x in LEDGER if x["source_stage"] == 2]
        self.assertEqual([x["source_position_id"] for x in stage_two],
                         [f"SRC-POS-{i:04d}" for i in range(31, 51)])


    def test_stage_eight_character_batch(self):
        stage_eight = [x for x in LEDGER if x["source_stage"] == 8]
        self.assertEqual([x["source_position_id"] for x in stage_eight],
                         [f"SRC-POS-{i:04d}" for i in range(171, 213)])


    def test_stage_twenty_eight_acting_intent_batch(self):
        acting = [x for x in LEDGER if x["source_stage"] == 28]
        self.assertEqual([x["source_position_id"] for x in acting],
                         [f"SRC-POS-{i:04d}" for i in range(629, 646)])


    def test_stage_twenty_nine_key_pose_batch(self):
        key_poses = [x for x in LEDGER if x["source_stage"] == 29]
        self.assertEqual([x["source_position_id"] for x in key_poses],
                         [f"SRC-POS-{i:04d}" for i in range(646, 669)])


    def test_stage_thirty_motion_refinement_batch(self):
        motion = [x for x in LEDGER if x["source_stage"] == 30]
        self.assertEqual([x["source_position_id"] for x in motion],
                         [f"SRC-POS-{i:04d}" for i in range(669, 706)])

    def test_cross_cutting_batch_preserves_null_stage(self):
        cross = [x for x in LEDGER if x["source_number"] >= 1561]
        self.assertEqual([x["source_position_id"] for x in cross],
                         [f"SRC-POS-{i:04d}" for i in range(1561, 1586)])
        self.assertTrue(all(x["source_stage"] is None for x in cross))

    def test_rejects_self_reference(self):
        changed = copy.deepcopy(LEDGER)
        changed[0]["related_position_ids"].append(changed[0]["source_position_id"])
        self.assertTrue(any("invalid related position" in e for e in validate(SOURCE, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, changed)))

    def test_source_registry_is_not_mutated(self):
        changed_source = copy.deepcopy(SOURCE)
        changed_source[0]["applicability"] = "CORE"
        self.assertTrue(any("source registry row SRC-POS-0001 was mutated" in e for e in validate(changed_source, MANIFEST, SOURCE_TEXT, SOURCE_BYTES, LEDGER)))

if __name__ == "__main__":
    unittest.main()
