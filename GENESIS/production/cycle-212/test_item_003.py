import importlib.util, sys, unittest
from pathlib import Path
P=Path(__file__).with_name("item_003_audience_classifier.py")
S=importlib.util.spec_from_file_location("item003",P); M=importlib.util.module_from_spec(S); sys.modules[S.name]=M; S.loader.exec_module(M)
class AudienceTests(unittest.TestCase):
    def profile(self, **kw):
        p={"name":"Curious families","needs":["Shared learning"],"interests":["Nature"],"viewing_context":["Family viewing"],"accessibility_needs":[],"accessibility_review_status":"ASSESSED_NONE","accessibility_review_evidence":["Reviewed captions, contrast, audio clarity and interaction requirements."],"prior_knowledge":["Basic everyday knowledge"]}
        p.update(kw); return p
    def brief(self, **kw):
        b={"primary_audience":self.profile(),"audience_rationale":"Matches the educational purpose."}
        b.update(kw); return b
    def test_complete_profile_ready(self): self.assertEqual(M.classify(self.brief()).status,"READY_FOR_APPROVAL")
    def test_missing_primary_needs_input(self): self.assertEqual(M.classify(self.brief(primary_audience=None)).status,"NEEDS_INPUT")
    def test_missing_needs_needs_input(self): self.assertEqual(M.classify(self.brief(primary_audience=self.profile(needs=[]))).status,"NEEDS_INPUT")
    def test_missing_rationale_needs_input(self): self.assertEqual(M.classify(self.brief(audience_rationale=None)).status,"NEEDS_INPUT")
    def test_accessibility_not_reviewed_warning(self): self.assertEqual(M.classify(self.brief(primary_audience=self.profile(accessibility_review_status="NOT_ASSESSED",accessibility_review_evidence=[]))).status,"NEEDS_REVIEW")
    def test_duplicate_segment_names_rejected(self):
        with self.assertRaises(ValueError): M.classify(self.brief(secondary_audiences=[self.profile()]))
    def test_invalid_profile_field_rejected(self):
        with self.assertRaises(ValueError): M.classify(self.brief(primary_audience=self.profile(interests="nature")))
    def test_missing_prior_knowledge_needs_input(self):
        self.assertEqual(M.classify(self.brief(primary_audience=self.profile(prior_knowledge=[]))).status,"NEEDS_INPUT")
    def test_duplicate_profile_values_rejected(self):
        with self.assertRaises(ValueError):
            M.classify(self.brief(primary_audience=self.profile(interests=["Nature","nature"])))
    def test_duplicate_excluded_audiences_rejected(self):
        with self.assertRaises(ValueError):
            M.classify(self.brief(excluded_audiences=["Toddlers","toddlers"]))
    def test_many_secondary_audiences_have_no_arbitrary_default_limit(self):
        segments=[self.profile(name=f"segment-{i}") for i in range(6)]
        self.assertEqual(M.classify(self.brief(secondary_audiences=segments)).status,"READY_FOR_APPROVAL")
    def test_project_can_configure_secondary_audience_review_threshold(self):
        segments=[self.profile(name=f"segment-{i}") for i in range(3)]
        self.assertEqual(M.classify(self.brief(secondary_audiences=segments,secondary_audience_review_threshold=2)).status,"NEEDS_REVIEW")
    def test_assessed_accessibility_requires_evidence(self):
        with self.assertRaises(ValueError):
            M.classify(self.brief(primary_audience=self.profile(accessibility_review_evidence=[])))
    def test_accessibility_none_must_not_list_needs(self):
        with self.assertRaises(ValueError):
            M.classify(self.brief(primary_audience=self.profile(accessibility_needs=["Captions"])))
    def test_invalid_approval_timestamp_does_not_lock(self):
        b=self.brief(); b["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"tomorrow"}
        self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
    def test_valid_approval_locks(self):
        b=self.brief(); b["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}
        self.assertEqual(M.classify(b).status,"LOCKED")
    def test_empty_approval_does_not_lock(self):
        b=self.brief(); b["decision"]={"status":"APPROVED","approved_by":"","approved_at":""}
        self.assertEqual(M.classify(b).status,"READY_FOR_APPROVAL")
if __name__=="__main__": unittest.main()
