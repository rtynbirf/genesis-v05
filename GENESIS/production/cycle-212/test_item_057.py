import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item057",Path(__file__).with_name("item_057_differentiation.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 return {"conflict_package":{"item_id":"GEN-PROD-056","project_id":"P-1","conflict_system_sha256":"abc","approval_status":"NOT_APPROVED"},"differentiation_inputs":{"distinctive_premise":"A climate mystery told through communal memory","distinctive_conflict":"Truth versus collective survival","world_or_setting_signature":"A city whose streets move with the tides","character_relationship_signature":"Estranged siblings sharing memories","narrative_form_signature":"Alternating testimony and present action","emotional_signature":"Grief transformed into collective agency","visual_or_aesthetic_signature":"Hand-drawn tide maps and shifting architecture","audience_promise":"A mystery about who owns a shared past","reference_projects":[{"reference_id":"R1","title":"Reference One","creator_or_source":"Source One"}],"comparison_dimensions":["premise","narrative form","worldbuilding"],"claimed_differences":[{"dimension":"premise","work_feature":"Communal memory determines physical geography","reference_id":"R1","difference_explanation":"The supplied reference uses individual recollection, not shared civic memory","confidence":"MEDIUM"}],"supporting_evidence":[{"claim_dimension":"premise","evidence_id":"E1","source":"Comparative analysis paragraph 4","supports":"The reference describes individual recollection"}],"known_similarities":["Both works use a mystery structure"],"uncertainties":["The reference set is small"],"search_scope":"Three named works reviewed by the author"},"author":"Writer A","reviewer":"Reviewer B"}
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(M.compile_differentiation(inputs())["originality_verdict"],"NOT_ESTABLISHED")
 def test_deterministic_hash(self):self.assertEqual(M.compile_differentiation(inputs())["differentiation_sha256"],M.compile_differentiation(inputs())["differentiation_sha256"])
 def test_project_link(self):self.assertEqual(M.compile_differentiation(inputs())["project_id"],"P-1")
 def test_upstream_hash_link(self):self.assertEqual(M.compile_differentiation(inputs())["upstream_conflict_sha256"],"abc")
 def test_profile_has_eight_dimensions(self):self.assertEqual(len(M.compile_differentiation(inputs())["distinctive_profile"]),8)
 def test_reference_preserved(self):self.assertEqual(M.compile_differentiation(inputs())["comparison_matrix"]["reference_projects"][0]["reference_id"],"R1")
 def test_claim_preserved(self):self.assertEqual(len(M.compile_differentiation(inputs())["comparison_matrix"]["claimed_differences"]),1)
 def test_evidence_coverage(self):self.assertEqual(M.compile_differentiation(inputs())["evidence_coverage"]["dimensions_with_supporting_evidence"],1)
 def test_known_similarity_preserved(self):self.assertTrue(M.compile_differentiation(inputs())["known_similarities"])
 def test_uncertainty_preserved(self):self.assertTrue(M.compile_differentiation(inputs())["uncertainties"])
 def test_not_approved(self):self.assertEqual(M.compile_differentiation(inputs())["approval_status"],"NOT_APPROVED")
 def test_author_and_reviewer_differ(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_wrong_upstream(self):
  d=inputs();d["conflict_package"]["item_id"]="GEN-PROD-055"
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_approved_upstream_rejected(self):
  d=inputs();d["conflict_package"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_empty_signature_rejected(self):
  d=inputs();d["differentiation_inputs"]["distinctive_premise"]=""
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_reference_required(self):
  d=inputs();d["differentiation_inputs"]["reference_projects"]=[]
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_duplicate_reference_rejected(self):
  d=inputs();d["differentiation_inputs"]["reference_projects"].append(dict(d["differentiation_inputs"]["reference_projects"][0]))
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_minimum_dimensions(self):
  d=inputs();d["differentiation_inputs"]["comparison_dimensions"]=["premise","form"]
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_claim_must_reference_matrix(self):
  d=inputs();d["differentiation_inputs"]["claimed_differences"][0]["reference_id"]="UNKNOWN"
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_claim_confidence_enum(self):
  d=inputs();d["differentiation_inputs"]["claimed_differences"][0]["confidence"]="CERTAIN"
  with self.assertRaises(ValueError):M.compile_differentiation(d)
 def test_exact_input_contract(self):
  d=inputs();d["extra"]=True
  with self.assertRaises(ValueError):M.compile_differentiation(d)
if __name__=="__main__":unittest.main()
