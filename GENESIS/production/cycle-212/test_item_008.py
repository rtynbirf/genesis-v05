import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_008_subgenre_classifier.py");S=importlib.util.spec_from_file_location("item008",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
BASE={"genre_composition":{"primary_genre":"adventure","subgenres":["comedy","mystery"],"genre_blend":[{"genre":"fantasy","role":"supporting"}],"blend_relationship":"Mystery drives the plot; comedy supports character relationships.","audience_fit_rationale":"Gentle tone appropriate for family viewers.","age_suitability_reviewed":True}}
class SubgenreTests(unittest.TestCase):
 def test_complete_record_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_missing_primary_needs_input(self):self.assertEqual(M.classify({"genre_composition":{}}).status,"NEEDS_INPUT")
 def test_duplicate_subgenre_rejected(self):
  b={"genre_composition":{**BASE["genre_composition"],"subgenres":["comedy","Comedy"]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_primary_cannot_repeat_as_subgenre(self):
  b={"genre_composition":{**BASE["genre_composition"],"subgenres":["adventure"]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_invalid_blend_role_rejected(self):
  b={"genre_composition":{**BASE["genre_composition"],"genre_blend":[{"genre":"fantasy","role":"main"}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_blend_requires_explanation(self):
  b={"genre_composition":{**BASE["genre_composition"],"blend_relationship":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_age_review_required(self):
  b={"genre_composition":{**BASE["genre_composition"],"age_suitability_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_many_genres_need_review(self):
  b={"genre_composition":{**BASE["genre_composition"],"genre_blend":[{"genre":"fantasy","role":"supporting"},{"genre":"musical","role":"episodic"},{"genre":"drama","role":"tonal_influence"}]}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_thriller_influence_needs_review(self):
  b={"genre_composition":{**BASE["genre_composition"],"genre_blend":[{"genre":"thriller","role":"supporting"}]}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_valid_approval_locks(self):
  b={"genre_composition":{**BASE["genre_composition"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
