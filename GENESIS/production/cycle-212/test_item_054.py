import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item054",Path(__file__).with_name("item_054_main_theme.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 c={"item_id":"GEN-PROD-053","project_id":"P-1","creative_concept_sha256":"abc","selected_candidate_id":"C-1","concept_status":"DRAFT_FOR_ORIGINALITY_AND_CREATIVE_REVIEW","approval_status":"NOT_APPROVED"}
 ti={"theme_statement":"Responsibility requires sharing power","thematic_question":"Can care exist without control?","value_at_stake":"Freedom and mutual care","positive_value":"Trust","counter_value":"Control","protagonist_initial_belief":"Only I can protect everyone","protagonist_transformed_belief":"Protection requires shared agency","dramatic_expression":"The hero chooses to share the only map","recurring_motifs":["A locked compass","A map drawn by many hands"],"ambiguity_or_counterargument":"Sharing can expose vulnerable people to harm","audience_resonance":"Reflect on the tension between safety and autonomy"}
 return {"creative_concept":c,"theme_inputs":ti,"author":"Writer A","reviewer":"Reviewer B"}
class Tests(unittest.TestCase):
 def test_valid_theme(self):self.assertEqual(M.compile_main_theme(inputs())["theme_status"],"DRAFT_FOR_THEME_REVIEW")
 def test_deterministic_hash(self):self.assertEqual(M.compile_main_theme(inputs())["main_theme_sha256"],M.compile_main_theme(inputs())["main_theme_sha256"])
 def test_concept_hash_preserved(self):self.assertEqual(M.compile_main_theme(inputs())["creative_concept_sha256"],"abc")
 def test_project_preserved(self):self.assertEqual(M.compile_main_theme(inputs())["project_id"],"P-1")
 def test_candidate_preserved(self):self.assertEqual(M.compile_main_theme(inputs())["selected_candidate_id"],"C-1")
 def test_not_approved(self):self.assertEqual(M.compile_main_theme(inputs())["approval_status"],"NOT_APPROVED")
 def test_value_structure(self):self.assertEqual(M.compile_main_theme(inputs())["value_structure"]["positive_value"],"Trust")
 def test_character_transformation(self):self.assertIn("shared agency",M.compile_main_theme(inputs())["character_transformation"]["transformed_belief"])
 def test_motifs_preserved(self):self.assertEqual(len(M.compile_main_theme(inputs())["recurring_motifs"]),2)
 def test_ambiguity_preserved(self):self.assertIn("harm",M.compile_main_theme(inputs())["ambiguity_or_counterargument"])
 def test_distinct_reviewer_required(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_wrong_upstream_item_rejected(self):
  d=inputs();d["creative_concept"]["item_id"]="GEN-PROD-052"
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_approved_upstream_not_accepted_as_draft(self):
  d=inputs();d["creative_concept"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_missing_theme_statement(self):
  d=inputs();d["theme_inputs"]["theme_statement"]=""
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_missing_question(self):
  d=inputs();d["theme_inputs"]["thematic_question"]=""
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_same_opposing_values_rejected(self):
  d=inputs();d["theme_inputs"]["counter_value"]="Trust"
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_single_motif_rejected(self):
  d=inputs();d["theme_inputs"]["recurring_motifs"]=["A single motif"]
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_duplicate_motifs_rejected(self):
  d=inputs();d["theme_inputs"]["recurring_motifs"]=["Echo","echo"]
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_exact_input_contract(self):
  d=inputs();d["unexpected"]=1
  with self.assertRaises(ValueError):M.compile_main_theme(d)
 def test_missing_ambiguity_rejected(self):
  d=inputs();d["theme_inputs"]["ambiguity_or_counterargument"]=""
  with self.assertRaises(ValueError):M.compile_main_theme(d)
if __name__=="__main__":unittest.main()
