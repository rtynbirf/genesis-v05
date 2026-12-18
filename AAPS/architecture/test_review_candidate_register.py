import json
import unittest
from pathlib import Path
from validate_review_candidate_register import validate

ROOT = Path(__file__).resolve().parents[2]
DOSSIER = (ROOT / "AAPS/research/AAPS-SOURCE-REVIEW-001_production_list_critique_alternatives_decision_input.md").read_text(encoding="utf-8")
RECORDS = [json.loads(x) for x in (ROOT / "AAPS/research/review_candidate_register.v0.1.0.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
MANIFEST = json.loads((ROOT / "AAPS/research/review_candidate_register.v0.1.0.manifest.json").read_text(encoding="utf-8"))

class ReviewCandidateRegisterTests(unittest.TestCase):
    def test_all_enumerated_occurrences_match_source(self):
        self.assertEqual(validate(DOSSIER, RECORDS, MANIFEST), [])

    def test_missing_candidate_fails(self):
        self.assertTrue(any("expected" in e for e in validate(DOSSIER, RECORDS[:-1], MANIFEST)))

    def test_reordered_candidate_fails(self):
        changed = list(RECORDS)
        changed[0], changed[1] = changed[1], changed[0]
        self.assertTrue(any("ID/order mismatch" in e for e in validate(DOSSIER, changed, MANIFEST)))

    def test_modified_candidate_text_fails(self):
        changed = json.loads(json.dumps(RECORDS))
        changed[0]["verbatim_text"] = "rewritten"
        self.assertTrue(any("verbatim_text" in e for e in validate(DOSSIER, changed, MANIFEST)))

    def test_candidate_cannot_be_silently_adopted(self):
        changed = json.loads(json.dumps(RECORDS))
        changed[0]["status"] = "APPROVED"
        self.assertTrue(any("silently assessed" in e for e in validate(DOSSIER, changed, MANIFEST)))

if __name__ == "__main__":
    unittest.main()
