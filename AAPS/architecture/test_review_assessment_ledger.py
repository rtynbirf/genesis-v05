import unittest
from validate_review_assessment_ledger import validate

SOURCE = [{"candidate_id":"REV-ITEM-0001"}]
BASE = {
    "assessment_id":"AAPS-REV-ASSESS-0001",
    "source_candidate_id":"REV-ITEM-0001",
    "source_dossier":"dossier.md",
    "source_candidate_register":"register.jsonl",
    "source_text_locator":"candidate REV-ITEM-0001",
    "atomic_ideas":["evidence-backed gates"],
    "disposition":"retain",
    "own_decision":"Retain evidence contract.",
    "existing_mechanism_mapping":"existing gates",
    "evidence_basis":"source and existing architecture",
    "uncertainty":"status vocabulary",
    "reopening_condition":"route mapping",
    "implementation_status":"NOT_IMPLEMENTED_BY_THIS_ASSESSMENT",
    "authority":"ASSESSMENT_PROPOSAL_ONLY; no production execution or canonical cycle authority",
    "assessed_at":"2026-12-18"
}

class AssessmentLedgerTests(unittest.TestCase):
    def test_valid_record(self):
        self.assertEqual(validate(SOURCE, [BASE]), [])

    def test_unknown_source_candidate_rejected(self):
        item = dict(BASE, source_candidate_id="REV-ITEM-9999")
        self.assertTrue(any("unknown source candidate" in e for e in validate(SOURCE, [item])))

    def test_duplicate_assessment_rejected(self):
        self.assertTrue(any("duplicate assessment" in e for e in validate(SOURCE, [BASE, BASE])))

    def test_invalid_disposition_rejected(self):
        item = dict(BASE, disposition="approved")
        self.assertTrue(any("invalid disposition" in e for e in validate(SOURCE, [item])))

    def test_cannot_claim_implementation(self):
        item = dict(BASE, implementation_status="IMPLEMENTED")
        self.assertTrue(any("cannot claim implementation" in e for e in validate(SOURCE, [item])))

    def test_authority_boundary_required(self):
        item = dict(BASE, authority="approved")
        self.assertTrue(any("authority boundary" in e for e in validate(SOURCE, [item])))

if __name__ == "__main__":
    unittest.main()
