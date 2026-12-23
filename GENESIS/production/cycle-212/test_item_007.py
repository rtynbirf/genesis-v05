import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_007_genre_classifier.py");S=importlib.util.spec_from_file_location("item007",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
BASE={"genre":{"primary_genre":"adventure","genre_description":"Discovery-driven story","narrative_promise":"A journey with meaningful discoveries","audience_fit_rationale":"Fits the intended family audience","content_tone":"WARM"}}
class GenreTests(unittest.TestCase):
 def test_complete_genre_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_missing_genre_needs_input(self):self.assertEqual(M.classify({"genre":{}}).status,"NEEDS_INPUT")
 def test_invalid_genre_rejected(self):
  with self.assertRaises(ValueError):M.classify({"genre":{"primary_genre":"whatever"}})
 def test_missing_narrative_promise_needs_input(self):
  b={"genre":{**BASE["genre"],"narrative_promise":None}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_missing_audience_fit_needs_input(self):
  b={"genre":{**BASE["genre"],"audience_fit_rationale":None}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_horror_requires_review(self):
  b={"genre":{**BASE["genre"],"primary_genre":"horror"}};self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_thriller_requires_review(self):
  b={"genre":{**BASE["genre"],"primary_genre":"thriller"}};self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_explicit_age_approval_clears_genre_warning(self):
  b={"genre":{**BASE["genre"],"primary_genre":"horror","content_tone":"EXPLICITLY_APPROVED_FOR_AGE_GROUP"}};self.assertEqual(M.classify(b).status,"READY_FOR_APPROVAL")
 def test_valid_approval_locks(self):
  b={"genre":{**BASE["genre"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}};self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
