import unittest
from validate_review_assessment_ledger import validate

SOURCE = [{"candidate_id":"REV-ITEM-0001","source_dossier":"dossier.md","source_line":12}]
BASE = {
    "assessment_id":"AAPS-REV-ASSESS-0001",
    "source_candidate_id":"REV-ITEM-0001",
    "source_dossier":"dossier.md",
    "source_candidate_register":"AAPS/research/review_candidate_register.v0.1.0.jsonl",
    "source_text_locator":"candidate REV-ITEM-0001",
    "source_line":12,
    "source_register_blob_sha":"0123456789abcdef0123456789abcdef01234567",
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

    def test_missing_source_assessment_rejected(self):
        source = SOURCE + [{"candidate_id":"REV-ITEM-0002","source_dossier":"dossier.md","source_line":13}]
        self.assertTrue(any("coverage incomplete" in e for e in validate(source, [BASE])))

    def test_source_line_mismatch_rejected(self):
        item = dict(BASE, source_line=99)
        self.assertTrue(any("source_line does not match" in e for e in validate(SOURCE, [item])))

    def test_source_dossier_mismatch_rejected(self):
        item = dict(BASE, source_dossier="other.md")
        self.assertTrue(any("source_dossier does not match" in e for e in validate(SOURCE, [item])))

    def test_source_register_path_mismatch_rejected(self):
        item = dict(BASE, source_candidate_register="other.jsonl")
        self.assertTrue(any("register path mismatch" in e for e in validate(SOURCE, [item])))

    def test_source_locator_mismatch_rejected(self):
        item = dict(BASE, source_text_locator="unrelated")
        self.assertTrue(any("does not identify candidate" in e for e in validate(SOURCE, [item])))

    def test_malformed_source_blob_sha_rejected(self):
        item = dict(BASE, source_register_blob_sha="not-a-sha")
        self.assertTrue(any("40-character lowercase hex" in e for e in validate(SOURCE, [item])))

    def test_mixed_source_blob_shas_rejected(self):
        second = dict(BASE, assessment_id="AAPS-REV-ASSESS-0002",
                      source_candidate_id="REV-ITEM-0002",
                      source_register_blob_sha="abcdef0123456789abcdef0123456789abcdef01")
        source = SOURCE + [{"candidate_id":"REV-ITEM-0002","source_dossier":"dossier.md","source_line":13}]
        self.assertTrue(any("multiple source-register blob SHAs" in e for e in validate(source, [BASE, second])))

if __name__ == "__main__":
    unittest.main()
