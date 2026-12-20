import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item053",Path(__file__).with_name("item_053_creative_concept.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 candidate={"candidate_id":"CENTRAL-IDEA-001","candidate_statement":"A brave choice changes a fragile world"}
 pkg={"item_id":"GEN-PROD-052","project_id":"P-1","decision_status":"AUTHOR_REVIEW_REQUIRED","central_idea_candidates":[candidate],"central_idea_sha256":"abc"}
 ai={"theme":"Courage requires responsibility","dramatic_question":"Can the hero protect the world without controlling it?","protagonist":"A young cartographer","protagonist_want":"Map a shifting island","protagonist_need":"Trust other people","opposition":"A guardian who freezes change","stakes":"The island loses its memory","distinctive_mechanism":"Maps rewrite themselves when shared","world_rule":"Every unshared map slowly erases its place","emotional_promise":"Wonder mixed with bittersweet loss","visual_signature":"Ink coastlines moving like tides","ending_direction":"The hero gives the final map away","originality_comparison":"Compare against stories about living maps and memory loss"}
 return {"central_idea_package":pkg,"selected_candidate_id":"CENTRAL-IDEA-001","author_inputs":ai,"author":"Writer A","reviewer":"Reviewer B"}
class Tests(unittest.TestCase):
 def test_valid_concept(self):self.assertEqual(M.compile_creative_concept(inputs())["concept_status"],"DRAFT_FOR_ORIGINALITY_AND_CREATIVE_REVIEW")
 def test_deterministic_hash(self):self.assertEqual(M.compile_creative_concept(inputs())["creative_concept_sha256"],M.compile_creative_concept(inputs())["creative_concept_sha256"])
 def test_selected_candidate_linked(self):self.assertEqual(M.compile_creative_concept(inputs())["selected_candidate_id"],"CENTRAL-IDEA-001")
 def test_central_idea_preserved(self):self.assertIn("brave choice",M.compile_creative_concept(inputs())["central_idea_statement"])
 def test_project_id_preserved(self):self.assertEqual(M.compile_creative_concept(inputs())["project_id"],"P-1")
 def test_not_approved(self):self.assertEqual(M.compile_creative_concept(inputs())["approval_status"],"NOT_APPROVED")
 def test_reviewer_distinct(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_unknown_candidate_rejected(self):
  d=inputs();d["selected_candidate_id"]="CENTRAL-X"
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_wrong_package_rejected(self):
  d=inputs();d["central_idea_package"]["item_id"]="GEN-PROD-051"
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_bad_decision_status_rejected(self):
  d=inputs();d["central_idea_package"]["decision_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_missing_theme_rejected(self):
  d=inputs();d["author_inputs"]["theme"]=""
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_missing_dramatic_question_rejected(self):
  d=inputs();d["author_inputs"]["dramatic_question"]=""
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_missing_protagonist_need_rejected(self):
  d=inputs();d["author_inputs"]["protagonist_need"]=""
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_missing_opposition_rejected(self):
  d=inputs();d["author_inputs"]["opposition"]=""
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_missing_stakes_rejected(self):
  d=inputs();d["author_inputs"]["stakes"]=""
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_distinctive_dimensions_required(self):
  d=inputs();d["author_inputs"]["world_rule"]=d["author_inputs"]["distinctive_mechanism"]
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_originality_comparison_required(self):
  d=inputs();d["author_inputs"]["originality_comparison"]=""
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_exact_input_contract(self):
  d=inputs();d["extra"]=1
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
 def test_all_review_gates_present(self):self.assertGreaterEqual(len(M.compile_creative_concept(inputs())["review_gates"]),4)
 def test_candidate_package_must_be_object(self):
  d=inputs();d["central_idea_package"]=[]
  with self.assertRaises(ValueError):M.compile_creative_concept(d)
if __name__=="__main__":unittest.main()
