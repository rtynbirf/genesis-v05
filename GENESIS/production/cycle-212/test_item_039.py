import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item039",Path(__file__).with_name("item_039_visual_reference_library.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def ref(**kw):
 d={"reference_id":"R1","title":"Studio-owned shape study","creator":"GENESIS art team","source_url":"https://example.org/ref","source_type":"internal","kind":"illustration","date_created":"2026-01","accessed_at":"2026-12-20","rights_status":"cleared","license":"Work-for-hire agreement on file","attribution":"GENESIS art team","permitted_uses":["internal_research","storyboard","concept_art","production_asset"],"territory":"Worldwide","expiry_date":"N/A","restrictions":[],"visual_tags":["silhouette","shape language"],"relevance_note":"Study of readable character silhouettes","reviewer_id":"artist","owner_id":"producer"};d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-001","team_member_ids":["artist","producer"],"review_completed":True,"references":[ref()]};d.update(kw);return d
class Tests(unittest.TestCase):
 def test_ready(self):self.assertEqual(M.compile_visual_reference_library(brief())["status"],"READY_FOR_CREATIVE_RESEARCH")
 def test_pending_rights_blocks(self):self.assertEqual(M.compile_visual_reference_library(brief(references=[ref(rights_status="permission_pending",license="",permitted_uses=["internal_research"])]))["status"],"NEEDS_INPUT")
 def test_unknown_rights_blocks(self):self.assertEqual(M.compile_visual_reference_library(brief(references=[ref(rights_status="unknown",license="",permitted_uses=["internal_research"])]))["status"],"NEEDS_INPUT")
 def test_restricted_blocks(self):self.assertEqual(M.compile_visual_reference_library(brief(references=[ref(rights_status="restricted",license="",permitted_uses=[])]))["status"],"NEEDS_INPUT")
 def test_license_required(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(license="")]))
 def test_licensed_requires_attribution(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(rights_status="licensed",attribution="")]))
 def test_public_domain_requires_basis(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(rights_status="public_domain",license="")]))
 def test_owner_must_be_team(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(owner_id="stranger")]))
 def test_reviewer_must_be_team(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(reviewer_id="stranger")]))
 def test_url_must_be_http(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(source_url="file:///tmp/x")]))
 def test_invalid_kind(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(kind="unknown_kind")]))
 def test_invalid_use(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(permitted_uses=["resell"])]))
 def test_duplicate_ids(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(),ref()]))
 def test_no_references_needs_input(self):self.assertEqual(M.compile_visual_reference_library(brief(references=[]))["status"],"NEEDS_INPUT")
 def test_review_incomplete(self):self.assertEqual(M.compile_visual_reference_library(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_production_use_index(self):self.assertEqual(M.compile_visual_reference_library(brief())["usage_policy"]["cleared_for_production"],["R1"])
 def test_research_only_separated(self):self.assertEqual(M.compile_visual_reference_library(brief(references=[ref(rights_status="permission_pending",license="",permitted_uses=["internal_research"])]))["usage_policy"]["internal_research_only"],["R1"])
 def test_deterministic_hash(self):self.assertEqual(M.compile_visual_reference_library(brief())["visual_reference_library_sha256"],M.compile_visual_reference_library(brief())["visual_reference_library_sha256"])

 def test_unresolved_rights_cannot_allow_storyboard(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(rights_status="unknown",license="",permitted_uses=["storyboard"])]))
 def test_restricted_material_has_no_permitted_uses(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(rights_status="restricted",license="",permitted_uses=["internal_research"])]))
 def test_documented_rights_need_permitted_use(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(permitted_uses=[])]))
 def test_absolute_url_requires_host(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(source_url="https://")]))
 def test_date_metadata_required(self):
  with self.assertRaises(ValueError):M.compile_visual_reference_library(brief(references=[ref(date_created="")]))
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_visual_reference_library(d)["status"],"LOCKED")
 def test_cannot_approve_pending_rights(self):
  d=brief(references=[ref(rights_status="permission_pending",license="",permitted_uses=["internal_research"])])
  d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_visual_reference_library(d)
if __name__=="__main__":unittest.main()
