import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item049",Path(__file__).with_name("item_049_research_package.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 refs={"project_id":"P-1","references":[{"reference_id":"R-1","title":"Primary source","creator":"Author","kind":"paper","canonical_url":"https://example.org/r1","source_status":"verified","claim_ids":["C-1"]}]}
 claims={"project_id":"P-1","claims":[{"claim_id":"C-1","statement":"Synthetic fact","status":"FACT","supporting_reference_ids":["R-1"],"contradicting_reference_ids":[],"owner":"A","reviewer":"B","scope":"fixture","limitations":[]}]}
 return {"project_id":"P-1","research_brief":"Research a synthetic production question.","objectives":["Establish baseline"],"research_questions":["What is the baseline?"],"constraints":["Use primary sources"],"deliverables":["Research memo"],"owner":"A","reviewer":"B","due_date":"2027-01-15","reference_library":refs,"claim_ledger":claims}
class Tests(unittest.TestCase):
 def test_valid_package_ready(self):self.assertEqual(M.compile_research_package(inputs())["status"],"READY_FOR_REVIEW")
 def test_deterministic_hash(self):self.assertEqual(M.compile_research_package(inputs())["research_package_sha256"],M.compile_research_package(inputs())["research_package_sha256"])
 def test_source_map(self):self.assertIn("R-1",M.compile_research_package(inputs())["source_map"])
 def test_claim_map(self):self.assertIn("C-1",M.compile_research_package(inputs())["claim_map"])
 def test_coverage_counts(self):self.assertEqual(M.compile_research_package(inputs())["evidence_coverage"]["verified_sources"],1)
 def test_non_fact_stays_non_fact(self):
  d=inputs();d["claim_ledger"]["claims"][0].update(status="HYPOTHESIS",supporting_reference_ids=[])
  o=M.compile_research_package(d);self.assertEqual(o["claim_map"]["C-1"]["status"],"HYPOTHESIS");self.assertEqual(o["status"],"INCOMPLETE")
 def test_dispute_detected(self):
  d=inputs();d["claim_ledger"]["claims"][0].update(status="DISPUTED",contradicting_reference_ids=["R-2"]);d["reference_library"]["references"].append({"reference_id":"R-2","title":"Counter source","creator":"B","kind":"report","canonical_url":"https://example.org/r2","source_status":"verified","claim_ids":["C-1"]})
  self.assertEqual(len(M.compile_research_package(d)["contradictions"]),1)
 def test_unverified_source_gap(self):
  d=inputs();d["reference_library"]["references"][0]["source_status"]="unverified"
  self.assertIn("R-1:source_unverified",M.compile_research_package(d)["gaps"])
 def test_unlinked_source_gap(self):
  d=inputs();d["reference_library"]["references"][0]["claim_ids"]=[]
  self.assertTrue(M.compile_research_package(d)["unlinked_reference_ids"])
 def test_project_mismatch(self):
  d=inputs();d["claim_ledger"]["project_id"]="P-2"
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_unknown_reference_rejected(self):
  d=inputs();d["claim_ledger"]["claims"][0]["supporting_reference_ids"]=["R-X"]
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_fact_without_support_rejected(self):
  d=inputs();d["claim_ledger"]["claims"][0]["supporting_reference_ids"]=[]
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_due_date_validation(self):
  d=inputs();d["due_date"]="soon"
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_required_objective(self):
  d=inputs();d["objectives"]=[]
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_required_question(self):
  d=inputs();d["research_questions"]=[]
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_required_deliverable(self):
  d=inputs();d["deliverables"]=[]
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_exact_input_contract(self):
  d=inputs();d["surprise"]=1
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_duplicate_reference_rejected(self):
  d=inputs();d["reference_library"]["references"].append(d["reference_library"]["references"][0])
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_duplicate_claim_rejected(self):
  d=inputs();d["claim_ledger"]["claims"].append(d["claim_ledger"]["claims"][0])
  with self.assertRaises(ValueError):M.compile_research_package(d)
 def test_missing_collections_rejected(self):
  d=inputs();d["reference_library"]["references"]=None
  with self.assertRaises(ValueError):M.compile_research_package(d)
if __name__=="__main__":unittest.main()
