import unittest
from item_049_research_package import compile_dossier
def sample():
 return {"project_id":"DEMO-049","package_title":"Research handoff","version":"1.0","prepared_on":"2026-01-01","prepared_by":"RESEARCH","team_member_ids":["RESEARCH","CREATIVE"],"research_question":"What is the core audience context?","scope":"Synthetic demo","limitations":"No real research","sections":{"research_question":"Demo question","audience_context":"Demo audience","findings":"Synthetic findings","reference_library":["REF-1"],"fact_register":["FACT-1"],"rights_and_licenses":["RIGHTS-1"],"open_questions":["Validate audience assumption"],"recommendations":"Explore two creative directions","handoff_notes":"Confirm all sources before use"},"source_reference_ids":["REF-1"],"fact_claim_ids":["FACT-1"],"rights_record_ids":["RIGHTS-1"]}
class ResearchPackage049Tests(unittest.TestCase):
 def test_draft(self): self.assertEqual(compile_dossier(sample())["status"],"DRAFT")
 def test_request(self):
  p=sample();p["signoff"]={"requested":True};self.assertEqual(compile_dossier(p)["status"],"READY_FOR_APPROVAL")
 def test_lock(self):
  p=sample();p["signoff"]={"approved":True,"approved_by":"CREATIVE","decision_ref":"SIGN-49"};self.assertEqual(compile_dossier(p)["status"],"LOCKED")
 def test_missing_section(self):
  p=sample();del p["sections"]["findings"];self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_text_section(self):
  p=sample();p["sections"]["findings"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_wrong_list_section(self):
  p=sample();p["sections"]["reference_library"]="REF";self.assertTrue(compile_dossier(p)["errors"])
 def test_preparer_membership(self):
  p=sample();p["prepared_by"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_duplicate_reference_ids(self):
  p=sample();p["source_reference_ids"]=["REF-1","REF-1"];self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_references_warning(self):
  p=sample();p["source_reference_ids"]=[];self.assertTrue(compile_dossier(p)["warnings"])
 def test_missing_claim_links_warning(self):
  p=sample();p["fact_claim_ids"]=[];self.assertTrue(compile_dossier(p)["warnings"])
 def test_bad_signoff(self):
  p=sample();p["signoff"]={"approved":True,"approved_by":"OUT","decision_ref":"X"};self.assertNotEqual(compile_dossier(p)["status"],"LOCKED")
 def test_required_metadata(self):
  p=sample();p["version"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["research_package_sha256"],compile_dossier(sample())["research_package_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["research_package_sha256"];p["sections"]["findings"]="Changed";self.assertNotEqual(h,compile_dossier(p)["research_package_sha256"])
if __name__=="__main__": unittest.main()
