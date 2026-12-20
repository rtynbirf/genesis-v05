import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item055",Path(__file__).with_name("item_055_main_thought.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 theme={"item_id":"GEN-PROD-054","project_id":"P-1","main_theme_sha256":"themehash","main_theme":"Responsibility requires sharing power","theme_status":"DRAFT_FOR_THEME_REVIEW","approval_status":"NOT_APPROVED"}
 ti={"principal_thought":"Care without trust becomes control","because_clause":"Protection that denies agency eventually harms those it intends to protect","dramatic_demonstration":"The guardian's restrictions isolate the island","protagonist_choice":"The cartographer shares the only map","consequence":"The community can navigate together and accepts shared risk","counterexample_or_limit":"In immediate danger temporary restrictions may prevent harm","audience_takeaway":"Care must make room for agency","one_sentence_logline":"A young cartographer must share a living map to save an island from a guardian who fears change"}
 return {"main_theme_package":theme,"thought_inputs":ti,"author":"Writer A","reviewer":"Reviewer B"}
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(M.compile_main_thought(inputs())["thought_status"],"DRAFT_FOR_STORY_VALIDATION")
 def test_deterministic_hash(self):self.assertEqual(M.compile_main_thought(inputs())["principal_thought_sha256"],M.compile_main_thought(inputs())["principal_thought_sha256"])
 def test_theme_hash_link(self):self.assertEqual(M.compile_main_thought(inputs())["main_theme_sha256"],"themehash")
 def test_project_link(self):self.assertEqual(M.compile_main_thought(inputs())["project_id"],"P-1")
 def test_thought_preserved(self):self.assertIn("Care without trust",M.compile_main_thought(inputs())["principal_thought"])
 def test_reasoning_preserved(self):self.assertIn("agency",M.compile_main_thought(inputs())["reasoning"]["because"])
 def test_dramatic_choice_preserved(self):self.assertIn("shares",M.compile_main_thought(inputs())["reasoning"]["protagonist_choice"])
 def test_consequence_preserved(self):self.assertIn("navigate",M.compile_main_thought(inputs())["reasoning"]["consequence"])
 def test_counterexample_preserved(self):self.assertIn("temporary restrictions",M.compile_main_thought(inputs())["counterexample_or_limit"])
 def test_logline_preserved(self):self.assertIn("cartographer",M.compile_main_thought(inputs())["one_sentence_logline"])
 def test_not_approved(self):self.assertEqual(M.compile_main_thought(inputs())["approval_status"],"NOT_APPROVED")
 def test_reviewer_must_differ(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_wrong_upstream_item_rejected(self):
  d=inputs();d["main_theme_package"]["item_id"]="GEN-PROD-053"
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_upstream_approval_not_accepted(self):
  d=inputs();d["main_theme_package"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_missing_principal_thought(self):
  d=inputs();d["thought_inputs"]["principal_thought"]=""
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_missing_because(self):
  d=inputs();d["thought_inputs"]["because_clause"]=""
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_missing_dramatic_demonstration(self):
  d=inputs();d["thought_inputs"]["dramatic_demonstration"]=""
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_missing_choice(self):
  d=inputs();d["thought_inputs"]["protagonist_choice"]=""
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_missing_limit(self):
  d=inputs();d["thought_inputs"]["counterexample_or_limit"]=""
  with self.assertRaises(ValueError):M.compile_main_thought(d)
 def test_exact_input_contract(self):
  d=inputs();d["unexpected"]=True
  with self.assertRaises(ValueError):M.compile_main_thought(d)
if __name__=="__main__":unittest.main()
