import importlib.util, sys, unittest
from pathlib import Path
P=Path(__file__).with_name("item_002_purpose_classifier.py")
S=importlib.util.spec_from_file_location("item002",P); M=importlib.util.module_from_spec(S); sys.modules[S.name]=M; S.loader.exec_module(M)
class PurposeTests(unittest.TestCase):
    def good(self, **kw):
        b={"primary_purpose":"EDUCATION","purpose_statement":"Explain how plants grow.","intended_audience_change":"Viewer can name the basic growth stages.","success_criteria":["Viewer identifies three growth stages."]}
        b.update(kw); return M.classify(b)
    def test_complete_brief_ready(self): self.assertEqual(self.good().status,"READY_FOR_APPROVAL")
    def test_missing_primary_needs_input(self): self.assertEqual(self.good(primary_purpose=None).status,"NEEDS_INPUT")
    def test_unknown_primary_rejected(self):
        with self.assertRaises(ValueError): self.good(primary_purpose="VIRALITY")
    def test_multiple_primary_not_accepted(self):
        with self.assertRaises(ValueError): self.good(primary_purpose=["EDUCATION","ENTERTAINMENT"])
    def test_primary_cannot_repeat_as_secondary(self):
        with self.assertRaises(ValueError): self.good(secondary_purposes=["EDUCATION"])
    def test_unknown_secondary_rejected(self):
        with self.assertRaises(ValueError): self.good(secondary_purposes=["MAGIC"])
    def test_missing_success_criteria_needs_input(self):
        self.assertEqual(self.good(success_criteria=[]).status,"NEEDS_INPUT")
    def test_approval_locks_only_complete_record(self):
        b={"primary_purpose":"EDUCATION","purpose_statement":"Explain growth.","intended_audience_change":"Understand stages.","success_criteria":["Name stages."],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}
        self.assertEqual(M.classify(b).status,"LOCKED")
    def test_too_many_secondary_goes_to_review(self):
        self.assertEqual(self.good(secondary_purposes=["INFORMATION","ENTERTAINMENT","AWARENESS","COMMUNICATION"]).status,"NEEDS_REVIEW")
if __name__=="__main__": unittest.main()
