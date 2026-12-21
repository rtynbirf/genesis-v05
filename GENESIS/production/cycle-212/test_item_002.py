import importlib.util, sys, unittest
from pathlib import Path
P=Path(__file__).with_name("item_002_purpose_classifier.py")
S=importlib.util.spec_from_file_location("item002",P); M=importlib.util.module_from_spec(S); sys.modules[S.name]=M; S.loader.exec_module(M)

class PurposeTests(unittest.TestCase):
    def good(self, **kw):
        b={"primary_purpose":"EDUCATION","purpose_statement":"Explain how plants grow.",
           "intended_audience_change":"Viewer can name the basic growth stages.",
           "success_criteria":["Viewer identifies three growth stages."],
           "success_criteria_evidence":["Ask viewer to name stages after viewing; record correct responses."]}
        b.update(kw); return M.classify(b)

    def test_complete_brief_ready(self):
        result = self.good()
        self.assertEqual(result.status,"READY_FOR_APPROVAL")
        self.assertEqual(len(result.success_criteria_evidence),len(result.success_criteria))
    def test_missing_primary_needs_input(self): self.assertEqual(self.good(primary_purpose=None).status,"NEEDS_INPUT")
    def test_unknown_primary_rejected(self):
        with self.assertRaises(ValueError): self.good(primary_purpose="VIRALITY")
    def test_multiple_primary_not_accepted(self):
        with self.assertRaises(ValueError): self.good(primary_purpose=["EDUCATION","ENTERTAINMENT"])
    def test_blank_primary_rejected(self):
        with self.assertRaises(ValueError): self.good(primary_purpose="   ")
    def test_non_string_primary_rejected(self):
        with self.assertRaises(ValueError): self.good(primary_purpose=42)
    def test_primary_cannot_repeat_as_secondary(self):
        with self.assertRaises(ValueError): self.good(secondary_purposes=["EDUCATION"])
    def test_secondary_duplicates_case_insensitive(self):
        with self.assertRaises(ValueError): self.good(secondary_purposes=["information","INFORMATION"])
    def test_unknown_secondary_rejected(self):
        with self.assertRaises(ValueError): self.good(secondary_purposes=["MAGIC"])
    def test_secondary_must_be_array(self):
        with self.assertRaises(ValueError): self.good(secondary_purposes="INFORMATION")
    def test_missing_success_criteria_needs_input(self):
        self.assertEqual(self.good(success_criteria=[],success_criteria_evidence=[]).status,"NEEDS_INPUT")
    def test_empty_criterion_rejected(self):
        with self.assertRaises(ValueError): self.good(success_criteria=[" "])
    def test_missing_purpose_statement_needs_input(self):
        self.assertEqual(self.good(purpose_statement=None).status,"NEEDS_INPUT")
    def test_blank_purpose_statement_rejected(self):
        with self.assertRaises(ValueError): self.good(purpose_statement=" ")
    def test_missing_audience_change_needs_input(self):
        self.assertEqual(self.good(intended_audience_change=None).status,"NEEDS_INPUT")
    def test_blank_audience_change_rejected(self):
        with self.assertRaises(ValueError): self.good(intended_audience_change=" ")
    def test_approval_locks_only_complete_record(self):
        b={"primary_purpose":"EDUCATION","purpose_statement":"Explain growth.",
           "intended_audience_change":"Understand stages.","success_criteria":["Name stages."],
           "success_criteria_evidence":["Ask viewer to name the stages after viewing and record responses."],
           "decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}
        self.assertEqual(M.classify(b).status,"LOCKED")
    def test_incomplete_approval_does_not_lock(self):
        b={"primary_purpose":"EDUCATION","purpose_statement":"Explain growth.",
           "intended_audience_change":"Understand stages.","success_criteria":["Name stages."],
           "success_criteria_evidence":["Ask viewer to name the stages and record responses."],
           "decision":{"status":"APPROVED","approved_by":" ","approved_at":" "}}
        self.assertEqual(M.classify(b).status,"READY_FOR_APPROVAL")
    def test_many_secondary_purposes_are_not_arbitrarily_rejected(self):
        self.assertEqual(self.good(secondary_purposes=["INFORMATION","ENTERTAINMENT","AWARENESS","COMMUNICATION"]).status,"READY_FOR_APPROVAL")
    def test_project_can_configure_secondary_purpose_review_threshold(self):
        self.assertEqual(self.good(secondary_purposes=["INFORMATION","ENTERTAINMENT"],
            secondary_purpose_review_threshold=1).status,"NEEDS_REVIEW")
    def test_success_criteria_require_corresponding_evidence_method(self):
        self.assertEqual(self.good(success_criteria_evidence=[]).status,"NEEDS_INPUT")
    def test_evidence_method_count_must_match_criteria(self):
        with self.assertRaises(ValueError):
            self.good(success_criteria_evidence=["one","two"])
    def test_invalid_approval_timestamp_does_not_lock(self):
        self.assertEqual(self.good(decision={"status":"APPROVED","approved_by":"producer",
            "approved_at":"tomorrow"}).status,"READY_FOR_APPROVAL")
    def test_deterministic_output(self):
        self.assertEqual(M.classify({"primary_purpose":"EDUCATION","purpose_statement":"Explain growth.",
            "intended_audience_change":"Understand stages.","success_criteria":["Name stages."]}),
            M.classify({"primary_purpose":"EDUCATION","purpose_statement":"Explain growth.",
            "intended_audience_change":"Understand stages.","success_criteria":["Name stages."]}))

if __name__=="__main__": unittest.main()
