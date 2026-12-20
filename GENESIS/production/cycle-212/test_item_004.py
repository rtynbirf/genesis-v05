import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_004_age_classifier.py");S=importlib.util.spec_from_file_location("item004",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
REVIEW={k:"NONE" for k in ("violence","fear","language","sexual_content","substances","dangerous_imitation","complexity","accessibility")}
class AgeTests(unittest.TestCase):
 def brief(self,**kw):
  b={"age_group":{"minimum_age":6,"maximum_age":9,"label":"6–9","rationale":"Content and comprehension review."},"content_suitability_review":REVIEW};b.update(kw);return b
 def test_complete_ready(self):self.assertEqual(M.classify(self.brief()).status,"READY_FOR_APPROVAL")
 def test_missing_group_needs_input(self):self.assertEqual(M.classify(self.brief(age_group=None)).status,"NEEDS_INPUT")
 def test_min_greater_than_max_rejected(self):
  with self.assertRaises(ValueError):M.classify(self.brief(age_group={"minimum_age":10,"maximum_age":5}))
 def test_bool_age_rejected(self):
  with self.assertRaises(ValueError):M.classify(self.brief(age_group={"minimum_age":True,"maximum_age":9}))
 def test_unassessed_not_none(self):
  self.assertEqual(M.classify(self.brief(content_suitability_review={})).status,"NEEDS_INPUT")
 def test_moderate_requires_review(self):
  r=dict(REVIEW);r["fear"]="MODERATE";self.assertEqual(M.classify(self.brief(content_suitability_review=r)).status,"NEEDS_REVIEW")
 def test_high_requires_review(self):
  r=dict(REVIEW);r["dangerous_imitation"]="HIGH";self.assertEqual(M.classify(self.brief(content_suitability_review=r)).status,"NEEDS_REVIEW")
 def test_unknown_rating_rejected(self):
  r=dict(REVIEW);r["violence"]="MAYBE"
  with self.assertRaises(ValueError):M.classify(self.brief(content_suitability_review=r))
 def test_unhashable_rating_rejected(self):
  r=dict(REVIEW);r["violence"]=[]
  with self.assertRaises(ValueError):M.classify(self.brief(content_suitability_review=r))
 def test_non_string_rating_rejected(self):
  r=dict(REVIEW);r["fear"]=1
  with self.assertRaises(ValueError):M.classify(self.brief(content_suitability_review=r))
 def test_valid_approval_locks(self):
  b=self.brief();b["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"};self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
