import importlib.util, sys, unittest
from pathlib import Path
P=Path(__file__).with_name("item_005_platform_classifier.py")
S=importlib.util.spec_from_file_location("item005",P); M=importlib.util.module_from_spec(S); sys.modules[S.name]=M; S.loader.exec_module(M)

BASE={"viewing_platform":{"primary":{"name":"YouTube","category":"web_video"},"playback_context":{"device":"smart TV","screen":"large screen","audio":"stereo","viewing_environment":"home"},"rationale":"Audience research indicates connected-TV viewing."}}
class PlatformTests(unittest.TestCase):
 def test_complete_platform_ready(self): self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_missing_platform_needs_input(self): self.assertEqual(M.classify({"viewing_platform":{}}).status,"NEEDS_INPUT")
 def test_missing_context_needs_input(self):
  b={"viewing_platform":{"primary":{"name":"Netflix","category":"streaming_service"},"rationale":"Target service"}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_invalid_category_rejected(self):
  b={"viewing_platform":{"primary":{"name":"X","category":"broadcast_everywhere"}}}
  with self.assertRaises(ValueError): M.classify(b)
 def test_duplicate_platform_names_rejected(self):
  b={"viewing_platform":{"primary":{"name":"YouTube","category":"web_video"},"secondary":[{"name":"youtube","category":"social_video"}]}}
  with self.assertRaises(ValueError): M.classify(b)
 def test_context_must_be_strings(self):
  b={"viewing_platform":{"primary":{"name":"TV","category":"television"},"playback_context":{"screen":42}}}
  with self.assertRaises(ValueError): M.classify(b)
 def test_constraints_must_be_string_list(self):
  b={"viewing_platform":{"primary":{"name":"TV","category":"television"},"platform_constraints":"4K"}}
  with self.assertRaises(ValueError): M.classify(b)
 def test_small_screen_warning_requires_review(self):
  b={"viewing_platform":{"primary":{"name":"TikTok","category":"social_video"},"playback_context":{"device":"phone","audio":"speaker"},"rationale":"Mobile-first","decision":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_approval_locks_ready_decision(self):
  b={**BASE,"viewing_platform":{**BASE["viewing_platform"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
 def test_platform_is_distinct_from_distribution(self):
  self.assertIn("пункт 6",M.classify(BASE).distinction_from_distribution)

 def test_approval_rejects_malformed_timestamp(self):
  b={**BASE,"viewing_platform":{**BASE["viewing_platform"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"not-a-date"}}}
  result=M.classify(b)
  self.assertEqual(result.status,"NEEDS_REVIEW")
  self.assertIsNone(result.decision)
 def test_approval_rejects_timezone_naive_timestamp(self):
  b={**BASE,"viewing_platform":{**BASE["viewing_platform"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00"}}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_approval_accepts_explicit_utc_offset(self):
  b={**BASE,"viewing_platform":{**BASE["viewing_platform"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00+03:00"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
 def test_approval_rejects_blank_approver(self):
  b={**BASE,"viewing_platform":{**BASE["viewing_platform"],"decision":{"status":"APPROVED","approved_by":"  ","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
\nif __name__=="__main__": unittest.main()
