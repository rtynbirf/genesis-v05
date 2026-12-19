import unittest
from item_048_fact_assumption_register import compile_dossier
def sample():
 return {"project_id":"DEMO-048","team_member_ids":["RESEARCH","EDITOR"],"evidence":[{"id":"E1","source_title":"Demo source","source_url":"https://example.invalid/source","source_type":"document","accessed_on":"2026-01-01","recorded_by":"RESEARCH","excerpt_or_locator":"section 1","limitations":"Synthetic"}],"claims":[{"id":"C1","statement":"A supported demo claim","kind":"fact","status":"supported","owner_id":"EDITOR","rationale":"Example rationale","impact":"Story context","reviewed_on":"2026-01-01","evidence_ids":["E1"]}]}
class Fact048Tests(unittest.TestCase):
 def test_valid(self): self.assertEqual(compile_dossier(sample())["status"],"OPEN_ANALYSIS")
 def test_request(self):
  p=sample();p["decision"]={"requested":True};self.assertEqual(compile_dossier(p)["status"],"READY_FOR_APPROVAL")
 def test_lock(self):
  p=sample();p["decision"]={"approved":True,"approved_by":"EDITOR","decision_ref":"DEC-48"};self.assertEqual(compile_dossier(p)["status"],"LOCKED")
 def test_fact_without_evidence(self):
  p=sample();p["claims"][0]["evidence_ids"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_fact_unverified(self):
  p=sample();p["claims"][0]["status"]="unverified";self.assertTrue(compile_dossier(p)["errors"])
 def test_assumption_needs_plan(self):
  p=sample();p["claims"][0].update(kind="assumption",validation_plan="");self.assertTrue(compile_dossier(p)["errors"])
 def test_assumption_is_not_fact(self):
  p=sample();p["claims"][0].update(kind="assumption",status="supported",validation_plan="Interview users");self.assertTrue(compile_dossier(p)["warnings"])
 def test_hypothesis_needs_plan(self):
  p=sample();p["claims"][0].update(kind="hypothesis",validation_plan="");self.assertTrue(compile_dossier(p)["errors"])
 def test_dispute_needs_summary(self):
  p=sample();p["claims"][0].update(kind="disputed",dispute_summary="");self.assertTrue(compile_dossier(p)["errors"])
 def test_unknown_evidence(self):
  p=sample();p["claims"][0]["evidence_ids"]=["NO"];self.assertTrue(compile_dossier(p)["errors"])
 def test_owner_membership(self):
  p=sample();p["claims"][0]["owner_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_recorder_membership(self):
  p=sample();p["evidence"][0]["recorded_by"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_source_url(self):
  p=sample();p["evidence"][0]["source_url"]="file:///x";self.assertTrue(compile_dossier(p)["errors"])
 def test_contradicted_warning(self):
  p=sample();p["claims"][0]["kind"]="hypothesis";p["claims"][0]["validation_plan"]="Check";p["claims"][0]["status"]="contradicted";self.assertTrue(compile_dossier(p)["warnings"])
 def test_duplicate_claim(self):
  p=sample();p["claims"].append(dict(p["claims"][0]));self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_claims(self):
  p=sample();p["claims"]=[];self.assertEqual(compile_dossier(p)["status"],"NEEDS_INPUT")
 def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["fact_register_sha256"],compile_dossier(sample())["fact_register_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["fact_register_sha256"];p["claims"][0]["statement"]="Changed";self.assertNotEqual(h,compile_dossier(p)["fact_register_sha256"])
if __name__=="__main__": unittest.main()
