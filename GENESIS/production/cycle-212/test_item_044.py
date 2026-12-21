import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item044",Path(__file__).with_name("item_044_research_base.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def package(**kw):
 d={"package_id":"PKG-041","item_id":"GEN-PROD-041","title":"Motion and behaviour dossier","artifact_path":"GENESIS/production/cycle-212/ITEM_041_EVIDENCE.json","artifact_sha256":"a"*64,"dossier_sha256":"b"*64,"status":"LOCKED","created_at":"2026-12-20","reviewed_by":"lead","source_ids":["SRC-1","SRC-2"],"evidence_types":["observed","documented"],"rights_status":"cleared","permitted_use":"internal_reference","limitations":["Synthetic test fixture"]}
 d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-RESEARCH-001","review_completed":True,"team_member_ids":["researcher","lead"],"research_packages":[package()],"open_questions":[]}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_locked_package_ready(self):self.assertEqual(M.compile_research_base(brief())["status"],"READY_FOR_APPROVAL")
 def test_hash_stable(self):self.assertEqual(M.compile_research_base(brief())["research_base_sha256"],M.compile_research_base(brief())["research_base_sha256"])
 def test_hash_length(self):self.assertEqual(len(M.compile_research_base(brief())["research_base_sha256"]),64)
 def test_no_packages(self):self.assertIn("research_packages_missing",M.compile_research_base(brief(research_packages=[]))["gaps"])
 def test_review_gate(self):self.assertIn("review_not_completed",M.compile_research_base(brief(review_completed=False))["gaps"])
 def test_unlocked_package_blocks_ready(self):self.assertIn("packages_not_locked",M.compile_research_base(brief(research_packages=[package(status="READY_FOR_APPROVAL")]))["gaps"])
 def test_unknown_item_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(item_id="GEN-PROD-099")]))
 def test_duplicate_package_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(),package()]))
 def test_invalid_artifact_digest(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(artifact_sha256="bad")]))
 def test_invalid_dossier_digest(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(dossier_sha256="A"*64)]))
 def test_absolute_artifact_path_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(artifact_path="/tmp/dossier.json")]))
 def test_path_traversal_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(artifact_path="../outside.json")]))
 def test_reviewer_must_be_team_member(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(reviewed_by="outsider")]))
 def test_unknown_rights_blocks(self):self.assertIn("rights_review_required",M.compile_research_base(brief(research_packages=[package(rights_status="unknown",permitted_use="research_only",status="READY_FOR_APPROVAL")]))["gaps"])
 def test_pending_rights_blocks(self):self.assertIn("rights_review_required",M.compile_research_base(brief(research_packages=[package(rights_status="permission_pending",permitted_use="internal_reference")]))["gaps"])
 def test_restricted_production_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(rights_status="restricted",permitted_use="production")]))
 def test_research_only_package_not_ready(self):self.assertIn("research_only_packages",M.compile_research_base(brief(research_packages=[package(permitted_use="research_only",status="READY_FOR_APPROVAL")]))["gaps"])
 def test_research_only_locked_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base(brief(research_packages=[package(permitted_use="research_only")]))
 def test_open_question_blocks(self):self.assertIn("open_questions",M.compile_research_base(brief(open_questions=["Resolve source permission"]))["gaps"])
 def test_catalogue_aggregates_sources(self):
  out=M.compile_research_base(brief(research_packages=[package(),package(package_id="PKG-042",item_id="GEN-PROD-042",source_ids=["SRC-2","SRC-3"])]))
  self.assertEqual(out["catalogue"]["source_count"],3)
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"lead","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_research_base(d)["status"],"LOCKED")
 def test_non_team_approval_rejected(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"outsider","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_research_base(d)
 def test_incomplete_cannot_be_approved(self):
  d=brief(open_questions=["Resolve rights"]);d["decision"]={"status":"APPROVED","approved_by":"lead","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_research_base(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_research_base({**brief(),"extra":True})
if __name__=="__main__":unittest.main()
