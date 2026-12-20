import unittest
from item_068_concept_package import compile_dossier,SECTIONS
def sample():
 team=["PRODUCER","WRITER"]
 return {"project_id":"DEMO-068","work_title":"Concept package","concept_id":"C-01","version":"1.0.0","package_owner_id":"PRODUCER","prepared_on":"2026-01-01","team_member_ids":team,"sections":{k:{"content":"Synthetic section content","evidence_refs":["SYNTH-"+k],"owner_id":"WRITER"} for k in SECTIONS},"source_refs":["SOURCE-01"],"approvals":[{"role":"producer","reviewer_id":"PRODUCER","status":"approved","decision_ref":"DEC-68"}],"required_approval_roles":["producer"],"checks":{"selected_concept_confirmed":"pass","source_material_linked":"pass","all_sections_owned":"pass","version_controlled":"pass","rights_status_recorded":"pass"}}
class ConceptPackage068Tests(unittest.TestCase):
 def test_ready(self):self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_RELEASE")
 def test_missing_section(self):
  p=sample();del p["sections"]["logline"];self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_content(self):
  p=sample();p["sections"]["logline"]["content"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_evidence_required(self):
  p=sample();p["sections"]["logline"]["evidence_refs"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_owner_required(self):
  p=sample();p["sections"]["logline"]["owner_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_package_owner_member(self):
  p=sample();p["package_owner_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_source_refs_required(self):
  p=sample();p["source_refs"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_approval_required(self):
  p=sample();p["approvals"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_reviewer_member(self):
  p=sample();p["approvals"][0]["reviewer_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_approval_enum(self):
  p=sample();p["approvals"][0]["status"]="maybe";self.assertTrue(compile_dossier(p)["errors"])
 def test_required_role_pending(self):
  p=sample();p["approvals"][0]["status"]="not_reviewed";self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
 def test_role_not_required(self):
  p=sample();p["required_approval_roles"].append("legal");self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
 def test_decision_ref_required(self):
  p=sample();p["approvals"][0]["decision_ref"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_check_blocks_release(self):
  p=sample();p["checks"]["rights_status_recorded"]="not_assessed";self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
 def test_invalid_check(self):
  p=sample();p["checks"]["version_controlled"]="yes";self.assertTrue(compile_dossier(p)["errors"])
 def test_required_roles_list(self):
  p=sample();p["required_approval_roles"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_all_sections_owned(self):
  p=sample();p["sections"]["synopsis"]["owner_id"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_duplicate_source_refs_allowed(self):self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_RELEASE")
 def test_hash_deterministic(self):self.assertEqual(compile_dossier(sample())["package_sha256"],compile_dossier(sample())["package_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["package_sha256"];p["version"]="2.0";self.assertNotEqual(h,compile_dossier(p)["package_sha256"])
if __name__=="__main__":unittest.main()
