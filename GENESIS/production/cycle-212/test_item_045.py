import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item045",Path(__file__).with_name("item_045_rights_register.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def asset(**kw):
 d={"asset_id":"ASSET-1","asset_type":"image","title":"Test artwork","creator":"Creator A","rights_holder":"Studio A","origin_uri":"https://example.org/art","rights_basis":"commercial_license","license_identifier":"LIC-001","license_uri":"https://example.org/license","evidence_type":"signed_license","evidence_uri":"https://example.org/evidence","evidence_sha256":"a"*64,"permitted_uses":["adaptation","commercial_distribution"],"prohibited_uses":["training"],"territory_scope":"worldwide","territories":[],"valid_from":"2026-01-01","valid_until":"2027-01-01","attribution_text":"Credit Creator A","modification_allowed":True,"commercial_use_allowed":True,"reviewed_by":"legal","reviewed_at":"2026-12-20","notes":"Synthetic fixture"}
 d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-RIGHTS-001","team_member_ids":["legal","producer"],"assets":[asset()],"review_completed":True,"open_questions":[]}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_complete_register_ready(self):self.assertEqual(M.compile_rights_register(brief())["status"],"READY_FOR_APPROVAL")
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"legal","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_rights_register(d)["status"],"LOCKED")
 def test_deterministic_hash(self):self.assertEqual(M.compile_rights_register(brief())["rights_register_sha256"],M.compile_rights_register(brief())["rights_register_sha256"])
 def test_no_assets_needs_input(self):self.assertIn("assets_missing",M.compile_rights_register(brief(assets=[]))["gaps"])
 def test_review_gate(self):self.assertIn("review_not_completed",M.compile_rights_register(brief(review_completed=False))["gaps"])
 def test_unknown_rights_needs_input(self):self.assertTrue(any(x.endswith(":rights_unresolved") for x in M.compile_rights_register(brief(assets=[asset(rights_basis="unknown",commercial_use_allowed=False)]))["gaps"]))
 def test_pending_permission_needs_input(self):self.assertTrue(any(x.endswith(":rights_unresolved") for x in M.compile_rights_register(brief(assets=[asset(rights_basis="permission_pending",commercial_use_allowed=False)]))["gaps"]))
 def test_missing_evidence_needs_input(self):self.assertTrue(any(x.endswith(":evidence_missing") for x in M.compile_rights_register(brief(assets=[asset(evidence_type="none",evidence_uri=None,evidence_sha256=None)]))["gaps"]))
 def test_missing_permitted_use_needs_input(self):self.assertTrue(any(x.endswith(":permitted_uses_missing") for x in M.compile_rights_register(brief(assets=[asset(permitted_uses=[])]))["gaps"]))
 def test_duplicate_asset_rejected(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(),asset()]))
 def test_invalid_evidence_digest(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(evidence_sha256="bad")]))
 def test_reviewer_membership(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(reviewed_by="outsider")]))
 def test_invalid_url(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(origin_uri="file:///tmp/x")]))
 def test_country_scope_requires_country(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(territory_scope="country_specific",territories=[])]))
 def test_worldwide_scope_forbids_country_list(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(territories=["DE"])]))
 def test_validity_order(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(valid_from="2027-01-01",valid_until="2026-01-01")]))
 def test_noncommercial_license_conflict(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(rights_basis="cc_by_nc",commercial_use_allowed=True)]))
 def test_no_derivatives_conflict(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(rights_basis="cc_by_nd",modification_allowed=True)]))
 def test_overlapping_use_sets_rejected(self):
  with self.assertRaises(ValueError):M.compile_rights_register(brief(assets=[asset(prohibited_uses=["adaptation"])]))
 def test_nonmember_approval_rejected(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"outsider","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_rights_register(d)
 def test_open_question_blocks_approval(self):
  d=brief(open_questions=["Confirm rights holder"]);d["decision"]={"status":"APPROVED","approved_by":"legal","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_rights_register(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_rights_register({**brief(),"extra":True})
if __name__=="__main__":unittest.main()
