import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item050",Path(__file__).with_name("item_050_creative_handoff.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 ref={"reference_id":"R-1","title":"Primary source","creator":"Author","publisher":"Publisher","canonical_url":"https://example.org/r1","source_status":"verified","attribution":"Author, title","rights_record_id":"RIGHTS-1","quoted_material":None}
 claim={"statement":"A reviewed fact in a defined scope","status":"FACT","scope":"Synthetic fixture","limitations":[],"supporting_reference_ids":["R-1"],"contradicting_reference_ids":[]}
 rp={"item_id":"GEN-PROD-049","project_id":"P-1","status":"READY_FOR_REVIEW","gaps":[],"contradictions":[],"research_package_sha256":"abc","source_map":{"R-1":{"title":"Primary source"}},"claim_map":{"C-1":claim}}
 return {"project_id":"P-1","research_package":rp,"reference_library":{"project_id":"P-1","references":[ref]},"creative_brief":"Develop a short animated sequence.","creative_objectives":["Create a coherent visual story"],"medium":"2D animation","decision_owner":"Producer","creative_lead":"Director","constraints":["Respect source attribution"]}
class Tests(unittest.TestCase):
 def test_valid_handoff(self):self.assertEqual(M.compile_creative_development_input(inputs())["handoff_status"],"READY_FOR_CREATIVE_REVIEW")
 def test_deterministic_hash(self):self.assertEqual(M.compile_creative_development_input(inputs())["creative_input_sha256"],M.compile_creative_development_input(inputs())["creative_input_sha256"])
 def test_fact_transferred(self):self.assertEqual(len(M.compile_creative_development_input(inputs())["verified_facts"]),1)
 def test_source_provenance(self):self.assertEqual(M.compile_creative_development_input(inputs())["reference_provenance"][0]["reference_id"],"R-1")
 def test_hypothesis_separate(self):
  d=inputs();d["research_package"]["claim_map"]["C-1"].update(status="HYPOTHESIS",supporting_reference_ids=[])
  o=M.compile_creative_development_input(d);self.assertEqual(len(o["hypotheses_and_unknowns"]),1);self.assertFalse(o["verified_facts"])
 def test_unknown_separate(self):
  d=inputs();d["research_package"]["claim_map"]["C-1"].update(status="UNKNOWN",supporting_reference_ids=[])
  self.assertEqual(len(M.compile_creative_development_input(d)["hypotheses_and_unknowns"]),1)
 def test_disputed_separate(self):
  d=inputs();d["reference_library"]["references"].append({"reference_id":"R-2","source_status":"verified"})
  d["research_package"]["source_map"]["R-2"]={"title":"Counter source"}
  d["research_package"]["claim_map"]["C-1"].update(status="DISPUTED",contradicting_reference_ids=["R-2"])
  self.assertEqual(len(M.compile_creative_development_input(d)["disputed_or_rejected_claims"]),1)
 def test_rejected_separate(self):
  d=inputs();d["research_package"]["claim_map"]["C-1"].update(status="REJECTED",supporting_reference_ids=[],contradicting_reference_ids=["R-1"])
  self.assertEqual(len(M.compile_creative_development_input(d)["disputed_or_rejected_claims"]),1)
 def test_incomplete_research_blocked(self):
  d=inputs();d["research_package"]["status"]="INCOMPLETE"
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_open_gaps_blocked(self):
  d=inputs();d["research_package"]["gaps"]=["missing source"]
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_contradictions_blocked(self):
  d=inputs();d["research_package"]["contradictions"]=[{"claim_id":"C-1"}]
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_project_mismatch(self):
  d=inputs();d["reference_library"]["project_id"]="P-2"
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_missing_reference_blocked(self):
  d=inputs();d["reference_library"]["references"]=[]
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_unverified_source_blocked(self):
  d=inputs();d["reference_library"]["references"][0]["source_status"]="unverified"
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_fact_without_support_blocked(self):
  d=inputs();d["research_package"]["claim_map"]["C-1"]["supporting_reference_ids"]=[]
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_fact_with_contradiction_blocked(self):
  d=inputs();d["reference_library"]["references"].append({"reference_id":"R-2","source_status":"verified"});d["research_package"]["source_map"]["R-2"]={};d["research_package"]["claim_map"]["C-1"]["contradicting_reference_ids"]=["R-2"]
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_rights_record_not_clearance(self):
  d=inputs();d["reference_library"]["references"][0]["rights_record_id"]="RIGHTS-1"
  self.assertEqual(M.compile_creative_development_input(d)["rights_and_attribution"][0]["rights_clearance"],"RECORD_LINKED_NOT_CLEARED")
 def test_missing_rights_requires_review(self):
  d=inputs();d["reference_library"]["references"][0]["rights_record_id"]=None
  self.assertTrue(M.compile_creative_development_input(d)["requires_rights_review"])
 def test_exact_input_contract(self):
  d=inputs();d["extra"]="x"
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_required_objective(self):
  d=inputs();d["creative_objectives"]=[]
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
 def test_unsupported_claim_status(self):
  d=inputs();d["research_package"]["claim_map"]["C-1"]["status"]="MAGIC"
  with self.assertRaises(ValueError):M.compile_creative_development_input(d)
if __name__=="__main__":unittest.main()
