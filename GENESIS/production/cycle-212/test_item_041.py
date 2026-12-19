import importlib.util, sys, unittest
from pathlib import Path
P=Path(__file__).with_name("item_041_movement_study.py")
S=importlib.util.spec_from_file_location("item041",P); M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def subject(): return {"subject_id":"OBJ-01","description":"A small wooden puppet","scale":"human-scale","material_or_body_type":"wood, articulated joints","movement_goal":"Walk, stop and recover balance"}
def source(): return {"source_id":"SRC-01","title":"Human gait biomechanics study","creator":"Example Research Group","url":"https://example.org/gait-study","source_type":"peer_reviewed_paper","published_or_recorded_at":"2024","accessed_at":"2026-12-20","locator":"Figures 2-4, gait cycle analysis","rights_status":"research_only","reviewer_id":"researcher"}
def study(): return {"study_id":"MOV-01","subject_id":"OBJ-01","source_id":"SRC-01","movement_type":"locomotion","evidence_level":"published_analysis","phases":["anticipation","initiation","action","settling"],"properties":["trajectory","timing","weight","balance","contact"],"observations":["Alternating support phases","Centre of mass shifts over the support foot"],"timing_model":"Two alternating support phases per cycle; exact timing to be adapted","trajectory_model":"Alternating foot arcs with centre-of-mass transfer","physical_principles":["Support polygon","Centre of mass","Inertia"],"animation_translation":"Stage weight transfer before lifting the opposite foot; preserve foot contact during support.","uncertainties":["Puppet joint limits require a separate rig test"],"reviewer_id":"researcher","status":"approved"}
def brief(**kw):
 d={"project_id":"GENESIS-MOTION-001","review_completed":True,"team_member_ids":["researcher","producer"],"creative_context":{"medium":"3D animated short","style_goal":"Grounded, readable physicality","intended_application":"Character animation blocking","constraints":["Stylized proportions","Limited rig controls"]},"subjects":[subject()],"sources":[source()],"studies":[study()],"open_questions":[]}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_complete_study_ready(self): self.assertEqual(M.compile_movement_study(brief())["status"],"READY_FOR_APPROVAL")
 def test_unreviewed_needs_input(self): self.assertEqual(M.compile_movement_study(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_missing_subjects_needs_input(self): self.assertEqual(M.compile_movement_study(brief(subjects=[]))["status"],"NEEDS_INPUT")
 def test_missing_sources_needs_input(self): self.assertEqual(M.compile_movement_study(brief(sources=[]))["status"],"NEEDS_INPUT")
 def test_missing_studies_needs_input(self): self.assertEqual(M.compile_movement_study(brief(studies=[]))["status"],"NEEDS_INPUT")
 def test_unknown_subject_rejected(self):
  d=brief();d["studies"][0]["subject_id"]="missing"
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_unknown_source_rejected(self):
  d=brief();d["studies"][0]["source_id"]="missing"
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_duplicate_subject_rejected(self):
  d=brief();d["subjects"].append(subject())
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_duplicate_source_rejected(self):
  d=brief();d["sources"].append(source())
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_duplicate_study_rejected(self):
  d=brief();d["studies"].append(study())
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_invalid_source_url_rejected(self):
  d=brief();d["sources"][0]["url"]="not-a-url"
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_reviewer_must_be_team_member(self):
  d=brief();d["sources"][0]["reviewer_id"]="outsider"
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_invalid_movement_type_rejected(self):
  d=brief();d["studies"][0]["movement_type"]="teleport"
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_invalid_phase_rejected(self):
  d=brief();d["studies"][0]["phases"]=["magic"]
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_invalid_property_rejected(self):
  d=brief();d["studies"][0]["properties"]=["vibes"]
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_hypothesis_not_approved_as_fact(self):
  d=brief();d["studies"][0]["evidence_level"]="hypothesis"
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_hypothesis_keeps_dossier_open(self):
  d=brief();d["studies"][0].update(evidence_level="hypothesis",status="research")
  self.assertEqual(M.compile_movement_study(d)["status"],"NEEDS_INPUT")
 def test_unknown_rights_prevent_approval(self):
  d=brief();d["sources"][0]["rights_status"]="unknown"
  self.assertEqual(M.compile_movement_study(d)["status"],"NEEDS_INPUT")
 def test_open_question_prevents_ready(self):
  self.assertEqual(M.compile_movement_study(brief(open_questions=["Confirm puppet foot contact model"]))["status"],"NEEDS_INPUT")
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_movement_study(d)["status"],"LOCKED")
 def test_cannot_approve_incomplete_study(self):
  d=brief(open_questions=["Resolve rig limits"]);d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_movement_study(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_movement_study({**brief(),"surprise":True})
 def test_deterministic_hash(self):
  self.assertEqual(M.compile_movement_study(brief())["movement_study_sha256"],M.compile_movement_study(brief())["movement_study_sha256"])
if __name__=="__main__":unittest.main()
