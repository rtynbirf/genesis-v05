import unittest
from item_046_license_compliance import compile_dossier
def sample():
 return {"project_id":"DEMO-046","team_member_ids":["PROD","LEGAL"],"resources":[{"id":"R1","resource_type":"image","title":"Demo image","creator":"Artist","source_url":"https://example.invalid/image","intended_use":"production","license_ids":["L1"],"owner_or_supplier":"Supplier","limitations":"Synthetic","commercial_context":False,"distribution_required":False,"attribution_placement":"credits"}],"licenses":[{"id":"L1","resource_id":"R1","license_family":"cc_by","license_name":"Creative Commons Attribution","license_version":"4.0","license_url":"https://creativecommons.org/licenses/by/4.0/","licensor":"Artist","status":"granted","verified_by":"LEGAL","verified_on":"2026-01-01","evidence_reference":"DEMO-EVIDENCE","limitations":"Synthetic placeholder","permitted_uses":["research","internal","production","distribution"],"obligations":["Provide attribution"],"attribution_required":True,"attribution_text":"Artist, Demo image, CC BY 4.0","modification_allowed":True,"commercial_use_allowed":True,"redistribution_allowed":True}]}
class License046Tests(unittest.TestCase):
 def test_valid(self): self.assertEqual(compile_dossier(sample())["status"],"OPEN_ANALYSIS")
 def test_request(self):
  p=sample();p["decision"]={"requested":True};self.assertEqual(compile_dossier(p)["status"],"READY_FOR_APPROVAL")
 def test_lock(self):
  p=sample();p["decision"]={"approved":True,"approved_by":"LEGAL","decision_ref":"DEC-046"};self.assertEqual(compile_dossier(p)["status"],"LOCKED")
 def test_unknown_status(self):
  p=sample();p["licenses"][0]["status"]="unknown";self.assertTrue(any("not active" in e for e in compile_dossier(p)["errors"]))
 def test_revoked(self):
  p=sample();p["licenses"][0]["status"]="revoked";self.assertTrue(compile_dossier(p)["errors"])
 def test_missing_license(self):
  p=sample();p["resources"][0]["license_ids"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_reference(self):
  p=sample();p["resources"][0]["license_ids"]=["NO"];self.assertTrue(compile_dossier(p)["errors"])
 def test_cross_resource_reference(self):
  p=sample();p["licenses"][0]["resource_id"]="OTHER";self.assertTrue(any("another resource" in e for e in compile_dossier(p)["errors"]))
 def test_use_not_permitted(self):
  p=sample();p["licenses"][0]["permitted_uses"]=["research"];self.assertTrue(any("not permitted" in e for e in compile_dossier(p)["errors"]))
 def test_adaptation_block(self):
  p=sample();p["resources"][0]["intended_use"]="adaptation";p["licenses"][0]["permitted_uses"].append("adaptation");p["licenses"][0]["modification_allowed"]=False;self.assertTrue(any("adaptation prohibited" in e for e in compile_dossier(p)["errors"]))
 def test_commercial_block(self):
  p=sample();p["resources"][0]["commercial_context"]=True;p["licenses"][0]["commercial_use_allowed"]=False;self.assertTrue(any("commercial use prohibited" in e for e in compile_dossier(p)["errors"]))
 def test_redistribution_block(self):
  p=sample();p["resources"][0]["distribution_required"]=True;p["licenses"][0]["redistribution_allowed"]=False;self.assertTrue(any("redistribution prohibited" in e for e in compile_dossier(p)["errors"]))
 def test_attribution_text_required(self):
  p=sample();p["licenses"][0]["attribution_text"]="";self.assertTrue(any("attribution_text required" in e for e in compile_dossier(p)["errors"]))
 def test_attribution_placement_required(self):
  p=sample();p["resources"][0]["attribution_placement"]="";self.assertTrue(any("attribution placement" in e for e in compile_dossier(p)["errors"]))
 def test_conditional_obligations(self):
  p=sample();p["licenses"][0]["status"]="conditional";p["licenses"][0]["obligations"]=[];self.assertTrue(any("conditional license" in e for e in compile_dossier(p)["errors"]))
 def test_verifier_membership(self):
  p=sample();p["licenses"][0]["verified_by"]="OUTSIDER";self.assertTrue(any("verifier must belong" in e for e in compile_dossier(p)["errors"]))
 def test_invalid_license_family(self):
  p=sample();p["licenses"][0]["license_family"]="made_up";self.assertTrue(any("invalid license_family" in e for e in compile_dossier(p)["errors"]))
 def test_boolean_contract(self):
  p=sample();p["licenses"][0]["commercial_use_allowed"]="yes";self.assertTrue(any("must be boolean" in e for e in compile_dossier(p)["errors"]))
 def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["license_register_sha256"],compile_dossier(sample())["license_register_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["license_register_sha256"];p["resources"][0]["title"]="Changed";self.assertNotEqual(h,compile_dossier(p)["license_register_sha256"])
 def test_empty_resources(self):
  p=sample();p["resources"]=[];self.assertEqual(compile_dossier(p)["status"],"NEEDS_INPUT")
 def test_duplicate_ids(self):
  p=sample();p["resources"].append(dict(p["resources"][0]));self.assertTrue(any("duplicate resources id" in e for e in compile_dossier(p)["errors"]))
 def test_non_http_source(self):
  p=sample();p["resources"][0]["source_url"]="file:///x";self.assertTrue(any("source_url must be http" in e for e in compile_dossier(p)["errors"]))
 def test_unknown_resource_type(self):
  p=sample();p["resources"][0]["resource_type"]="magic";self.assertTrue(any("invalid resource_type" in e for e in compile_dossier(p)["errors"]))
if __name__=="__main__": unittest.main()
