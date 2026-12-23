import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item051",Path(__file__).with_name("item_051_initial_ideas.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 ci={"item_id":"GEN-PROD-050","project_id":"P-1","handoff_status":"READY_FOR_CREATIVE_REVIEW","requires_human_creative_approval":True,"creative_brief":"Create a short animated film.","creative_objectives":["Explore courage","Show consequences"],"creative_constraints":["Keep it suitable for families"],"verified_facts":[{"claim_id":"C-1","supporting_reference_ids":["R-1"]}],"hypotheses_and_unknowns":[{"claim_id":"C-2","status":"HYPOTHESIS","statement":"A speculative premise"}],"disputed_or_rejected_claims":[{"claim_id":"C-3"}],"creative_input_sha256":"abc"}
 return {"creative_input":ci,"idea_count":6,"generation_modes":["character_driven","world_driven","conflict_driven"],"author":"WP01"}
class Tests(unittest.TestCase):
 def test_generates_requested_count(self):self.assertEqual(len(M.compile_initial_ideas(inputs())["ideas"]),6)
 def test_deterministic_hash(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas_sha256"],M.compile_initial_ideas(inputs())["ideas_sha256"])
 def test_stable_ids(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas"][0]["idea_id"],"IDEA-001")
 def test_multiple_modes(self):self.assertEqual(len(M.compile_initial_ideas(inputs())["diversity_report"]["modes_used"]),3)
 def test_unapproved_by_default(self):self.assertEqual(M.compile_initial_ideas(inputs())["approval_status"],"NOT_APPROVED")
 def test_selection_required(self):self.assertTrue(all(x["selection_required"] for x in M.compile_initial_ideas(inputs())["ideas"]))
 def test_idea_not_fact(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas"][0]["development_status"],"UNSELECTED_IDEA_SEED")
 def test_fact_provenance(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas"][0]["research_basis"]["claim_id"],"C-1")
 def test_hypothesis_label_preserved(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas"][0]["hypothesis_prompts"][0]["status"],"HYPOTHESIS")
 def test_hypothesis_validation_required(self):self.assertTrue(M.compile_initial_ideas(inputs())["ideas"][0]["hypothesis_prompts"][0]["must_be_validated_before_factual_use"])
 def test_disputed_excluded(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas"][0]["excluded_disputed_claim_ids"],["C-3"])
 def test_constraints_preserved(self):self.assertEqual(M.compile_initial_ideas(inputs())["ideas"][0]["constraints_preserved"],["Keep it suitable for families"])
 def test_incomplete_handoff_blocked(self):
  d=inputs();d["creative_input"]["handoff_status"]="INCOMPLETE"
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_missing_approval_gate_blocked(self):
  d=inputs();d["creative_input"]["requires_human_creative_approval"]=False
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_minimum_count(self):
  d=inputs();d["idea_count"]=2
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_maximum_count(self):
  d=inputs();d["idea_count"]=31
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_invalid_mode(self):
  d=inputs();d["generation_modes"]=["magic"]
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_duplicate_modes(self):
  d=inputs();d["generation_modes"]=["world_driven","world_driven"]
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_missing_objectives(self):
  d=inputs();d["creative_input"]["creative_objectives"]=[]
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
 def test_exact_input_contract(self):
  d=inputs();d["extra"]=1
  with self.assertRaises(ValueError):M.compile_initial_ideas(d)
if __name__=="__main__":unittest.main()
