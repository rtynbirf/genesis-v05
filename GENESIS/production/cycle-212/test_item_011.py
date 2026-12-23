import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_011_content_mix.py");S=importlib.util.spec_from_file_location("item011",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
BASE={"content_mix":{"primary_pillar":"educational","secondary_pillars":["entertainment"],"learning_outcomes":["Explain the water cycle"],"information_sources":["National meteorological service"],"entertainment_promise":"A funny adventure","integration_rationale":"The characters discover the science while solving a playful problem.","audience_fit_reviewed":True,"factual_accuracy_reviewed":True,"assessment_method":"Viewer comprehension questions and expert fact review."}}
class ContentMixTests(unittest.TestCase):
 def test_complete_record_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_empty_needs_input(self):self.assertEqual(M.classify({"content_mix":{}}).status,"NEEDS_INPUT")
 def test_invalid_primary_rejected(self):
  with self.assertRaises(ValueError):M.classify({"content_mix":{"primary_pillar":"commercial"}})
 def test_duplicate_pillars_rejected(self):
  with self.assertRaises(ValueError):M.classify({"content_mix":{**BASE["content_mix"],"secondary_pillars":["entertainment","entertainment"]}})
 def test_primary_cannot_repeat(self):
  with self.assertRaises(ValueError):M.classify({"content_mix":{**BASE["content_mix"],"secondary_pillars":["educational"]}})
 def test_educational_requires_outcomes(self):
  b={"content_mix":{**BASE["content_mix"],"learning_outcomes":[]}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_informational_requires_sources(self):
  b={"content_mix":{**BASE["content_mix"],"primary_pillar":"informational","secondary_pillars":[],"information_sources":[]}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_audience_review_required(self):
  b={"content_mix":{**BASE["content_mix"],"audience_fit_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_fact_review_required_for_educational(self):
  b={"content_mix":{**BASE["content_mix"],"factual_accuracy_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_integration_rationale_required(self):
  b={"content_mix":{**BASE["content_mix"],"integration_rationale":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_valid_approval_locks(self):
  b={"content_mix":{**BASE["content_mix"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
