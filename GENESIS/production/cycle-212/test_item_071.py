"""Contract tests for GEN-PROD-071."""
import unittest
from item_071_story_phases import validate_story_phases, compile_story_phases

def sample():
    return {
        "story_id": "SYNTH-071",
        "phase_contract": ["beginning", "development", "climax", "ending"],
        "evidence": [{"id": f"E{i}", "kind": "synthetic"} for i in range(4)],
        "beats": [
            {"id": f"B{i}", "phase": p, "summary": f"Beat {i}",
             "purpose": "Advance the story", "evidence_refs": [f"E{i}"]}
            for i, p in enumerate(("beginning", "development", "climax", "ending"))
        ],
    }

class StoryPhaseTests(unittest.TestCase):
    def test_valid_document(self): self.assertTrue(validate_story_phases(sample()).valid)
    def test_all_phases_covered(self): self.assertEqual(len(validate_story_phases(sample()).covered_phases), 4)
    def test_compile_groups_beats(self): self.assertEqual(compile_story_phases(sample())["total_beats"], 4)
    def test_compile_phase_keys(self): self.assertEqual(list(compile_story_phases(sample())["beats_by_phase"]), ["beginning", "development", "climax", "ending"])
    def test_missing_beats(self):
        d=sample(); d["beats"]=[]
        self.assertIn("BEATS_REQUIRED", [f.code for f in validate_story_phases(d).findings])
    def test_missing_beginning(self):
        d=sample(); d["beats"]=d["beats"][1:]
        self.assertIn("PHASE_MISSING", [f.code for f in validate_story_phases(d).findings])
    def test_missing_development(self):
        d=sample(); d["beats"]=[b for b in d["beats"] if b["phase"]!="development"]
        self.assertIn("PHASE_MISSING", [f.code for f in validate_story_phases(d).findings])
    def test_missing_climax(self):
        d=sample(); d["beats"]=[b for b in d["beats"] if b["phase"]!="climax"]
        self.assertIn("PHASE_MISSING", [f.code for f in validate_story_phases(d).findings])
    def test_missing_ending(self):
        d=sample(); d["beats"]=[b for b in d["beats"] if b["phase"]!="ending"]
        self.assertIn("PHASE_MISSING", [f.code for f in validate_story_phases(d).findings])
    def test_backward_order_rejected(self):
        d=sample(); d["beats"][2]["phase"]="beginning"
        self.assertIn("PHASE_ORDER", [f.code for f in validate_story_phases(d).findings])
    def test_invalid_phase_rejected(self):
        d=sample(); d["beats"][0]["phase"]="middle"
        self.assertIn("PHASE_INVALID", [f.code for f in validate_story_phases(d).findings])
    def test_duplicate_beat_id_rejected(self):
        d=sample(); d["beats"][1]["id"]="B0"
        self.assertIn("BEAT_ID_DUPLICATE", [f.code for f in validate_story_phases(d).findings])
    def test_duplicate_evidence_id_rejected(self):
        d=sample(); d["evidence"][1]["id"]="E0"
        self.assertIn("EVIDENCE_DUPLICATE", [f.code for f in validate_story_phases(d).findings])
    def test_dangling_evidence_rejected(self):
        d=sample(); d["beats"][0]["evidence_refs"]=["NOPE"]
        self.assertIn("EVIDENCE_DANGLING", [f.code for f in validate_story_phases(d).findings])
    def test_empty_evidence_refs_rejected(self):
        d=sample(); d["beats"][0]["evidence_refs"]=[]
        self.assertIn("EVIDENCE_REQUIRED", [f.code for f in validate_story_phases(d).findings])
    def test_empty_summary_rejected(self):
        d=sample(); d["beats"][0]["summary"]=" "
        self.assertIn("TEXT_REQUIRED", [f.code for f in validate_story_phases(d).findings])
    def test_empty_purpose_rejected(self):
        d=sample(); d["beats"][0]["purpose"]=""
        self.assertIn("TEXT_REQUIRED", [f.code for f in validate_story_phases(d).findings])
    def test_wrong_contract_rejected(self):
        d=sample(); d["phase_contract"]=["beginning"]
        self.assertIn("PHASE_CONTRACT", [f.code for f in validate_story_phases(d).findings])
    def test_non_object_rejected(self):
        report=validate_story_phases([])
        self.assertFalse(report.valid)
        self.assertEqual(report.findings[0].code, "DOC_TYPE")
    def test_invalid_document_not_compiled(self):
        d=sample(); d["beats"].pop()
        with self.assertRaises(ValueError): compile_story_phases(d)

if __name__ == "__main__": unittest.main()
