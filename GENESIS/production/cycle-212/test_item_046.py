import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item046",Path(__file__).with_name("item_046_license_matrix.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def asset(**kw):
 d={"asset_id":"A-1","asset_type":"image","title":"Test asset","license_id":"CC-BY-4.0","license_version":"4.0","license_uri":"https://creativecommons.org/licenses/by/4.0/","evidence_sha256":"a"*64,"permitted_uses":["adaptation","commercial_distribution","distribution"],"prohibited_uses":["training"],"attribution_required":True,"attribution_text":"Creator / CC BY 4.0","modification_allowed":True,"commercial_use_allowed":True,"territory_scope":"worldwide","territories":[],"valid_from":"2026-01-01","valid_until":"2027-01-01","reviewed_by":"legal","reviewed_at":"2026-12-20","source_rights_record":"ASSET-1","notes":"synthetic"}
 d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-LICENSE-001","team_member_ids":["legal"],"required_uses":["adaptation","commercial_distribution"],"assets":[asset()],"review_completed":True,"open_questions":[]};d.update(kw);return d
class Tests(unittest.TestCase):
 def test_valid_matrix_ready(self):self.assertEqual(M.compile_license_matrix(brief())["status"],"READY_FOR_APPROVAL")
 def test_hash_deterministic(self):self.assertEqual(M.compile_license_matrix(brief())["license_matrix_sha256"],M.compile_license_matrix(brief())["license_matrix_sha256"])
 def test_asset_types_supported(self):
  for t in M.TYPES:self.assertEqual(M.compile_license_matrix(brief(assets=[asset(asset_type=t)]))["asset_count"],1)
 def test_missing_asset(self):self.assertIn("assets_missing",M.compile_license_matrix(brief(assets=[]))["coverage"]["gaps"])
 def test_missing_use(self):self.assertIn("A-1:required_uses_not_covered",M.compile_license_matrix(brief(assets=[asset(permitted_uses=["adaptation"])] ) )["coverage"]["gaps"])
 def test_prohibited_required_use(self):self.assertIn("A-1:required_uses_prohibited",M.compile_license_matrix(brief(assets=[asset(permitted_uses=["adaptation"],prohibited_uses=["commercial_distribution"])]))["coverage"]["gaps"])
 def test_missing_attribution(self):self.assertIn("A-1:attribution_text_missing",M.compile_license_matrix(brief(assets=[asset(attribution_text="")]))["coverage"]["gaps"])
 def test_no_modification(self):self.assertIn("A-1:modification_not_permitted",M.compile_license_matrix(brief(assets=[asset(modification_allowed=False)]))["coverage"]["gaps"])
 def test_no_commercial_use(self):self.assertIn("A-1:commercial_use_not_permitted",M.compile_license_matrix(brief(assets=[asset(commercial_use_allowed=False)]))["coverage"]["gaps"])
 def test_unknown_territory(self):self.assertIn("A-1:territory_unknown",M.compile_license_matrix(brief(assets=[asset(territory_scope="unknown")]))["coverage"]["gaps"])
 def test_unbounded_term(self):self.assertIn("A-1:validity_unbounded_or_unknown",M.compile_license_matrix(brief(assets=[asset(valid_until=None)]))["coverage"]["gaps"])
 def test_duplicate_asset_rejected(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(),asset()]))
 def test_bad_digest_rejected(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(evidence_sha256="bad")]))
 def test_bad_license_url_rejected(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(license_uri="file:///x")]))
 def test_invalid_asset_type_rejected(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(asset_type="unknown")]))
 def test_overlapping_use_sets_rejected(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(prohibited_uses=["adaptation"])]))
 def test_country_scope_requires_list(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(territory_scope="country_specific")]))
 def test_worldwide_scope_forbids_list(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(territories=["DE"])]))
 def test_invalid_date_order(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(valid_from="2027-01-01",valid_until="2026-01-01")]))
 def test_reviewer_membership(self):
  with self.assertRaises(ValueError):M.compile_license_matrix(brief(assets=[asset(reviewed_by="outsider")]))
 def test_review_gate(self):self.assertIn("review_not_completed",M.compile_license_matrix(brief(review_completed=False))["coverage"]["gaps"])
 def test_human_approval(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"legal","approved_at":"2026-12-20"};self.assertEqual(M.compile_license_matrix(d)["status"],"LOCKED")
 def test_incomplete_cannot_be_approved(self):
  d=brief(assets=[asset(commercial_use_allowed=False)]);d["decision"]={"status":"APPROVED","approved_by":"legal","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_license_matrix(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_license_matrix({**brief(),"extra":True})
if __name__=="__main__":unittest.main()
