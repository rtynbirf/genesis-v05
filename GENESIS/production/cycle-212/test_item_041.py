import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_041_motion_research.py")
S=importlib.util.spec_from_file_location("item041",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def source(**kw):
 d={"source_id":"SRC-1","title":"Illustrative movement study","creator":"Example Research Group","source_url":"https://example.org/movement","source_type":"peer_reviewed_paper","published_at":"2024-01-01","accessed_at":"2026-12-20","subject":"Human gait","rights_status":"cleared","permitted_use":"internal_reference","reviewer_id":"researcher","limitations":["Synthetic fixture; not a scientific claim"]}
 d.update(kw);return d
def study(**kw):
 d={"study_id":"ST-1","source_id":"SRC-1","subject_kind":"human","subject_name":"Adult walking subject","motion_types":["locomotion","secondary_motion"],"context":"Level-ground walking","observation":"Alternating limb support and centre-of-mass transfer","biomechanics":"Weight transfers over the support foot","timing_profile":"Qualitative gait cycle; no measured frame count","evidence_type":"observed","confidence":"medium","observed_conditions":["level ground","normal walking speed"],"production_implications":["Stage readable weight transfer","Offset secondary motion"],"do_not_assume":["Do not infer exact speed from qualitative footage"]}
 d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-MOTION-001","review_completed":True,"team_member_ids":["researcher","producer"],"scope":{"work_format":"Stylized 3D animated short","subjects_of_interest":["human","animal","mechanical"],"animation_style":"Expressive stylized realism","intended_application":"Gait and secondary motion reference"},"sources":[source()],"studies":[study()],"open_questions":[]}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_complete_research_ready(self):self.assertEqual(M.compile_motion_research(brief())["status"],"READY_FOR_APPROVAL")
 def test_unreviewed_needs_input(self):self.assertEqual(M.compile_motion_research(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_missing_source_needs_input(self):self.assertEqual(M.compile_motion_research(brief(sources=[]))["status"],"NEEDS_INPUT")
 def test_missing_study_needs_input(self):self.assertEqual(M.compile_motion_research(brief(studies=[]))["status"],"NEEDS_INPUT")
 def test_invalid_source_url(self):
  d=brief();d["sources"][0]["source_url"]="no-url"
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_unknown_rights_blocks_production(self):
  d=brief();d["sources"][0].update(rights_status="unknown",permitted_use="research_only")
  self.assertEqual(M.compile_motion_research(d)["status"],"NEEDS_INPUT")
 def test_pending_permission_blocks_ready(self):
  d=brief();d["sources"][0].update(rights_status="permission_pending",permitted_use="internal_reference")
  self.assertEqual(M.compile_motion_research(d)["status"],"NEEDS_INPUT")
 def test_restricted_rights_blocks_ready(self):
  d=brief();d["sources"][0].update(rights_status="restricted",permitted_use="internal_reference")
  self.assertEqual(M.compile_motion_research(d)["status"],"NEEDS_INPUT")
 def test_unresolved_rights_cannot_production_use(self):
  d=brief();d["sources"][0].update(rights_status="unknown",permitted_use="production")
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_research_only_source_keeps_dossier_needs_input(self):
  d=brief();d["sources"][0]["permitted_use"]="research_only"
  self.assertEqual(M.compile_motion_research(d)["status"],"NEEDS_INPUT")
 def test_unknown_source_reference(self):
  d=brief();d["studies"][0]["source_id"]="missing"
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_invalid_subject_kind(self):
  d=brief();d["studies"][0]["subject_kind"]="alien"
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_invalid_motion_type(self):
  d=brief();d["studies"][0]["motion_types"]=["teleport"]
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_hypothesis_cannot_be_high_confidence(self):
  d=brief();d["studies"][0].update(evidence_type="hypothesis",confidence="high")
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_unknown_evidence_cannot_be_high_confidence(self):
  d=brief();d["studies"][0].update(evidence_type="unknown",confidence="high")
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_hypothesis_keeps_analysis_open(self):
  d=brief();d["studies"][0].update(evidence_type="hypothesis",confidence="low")
  self.assertEqual(M.compile_motion_research(d)["status"],"OPEN_ANALYSIS")
 def test_documented_evidence_requires_confidence(self):
  d=brief();d["studies"][0].update(evidence_type="documented",confidence="unrated")
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_open_question_keeps_analysis_open(self):
  self.assertEqual(M.compile_motion_research(brief(open_questions=["Verify surface friction"]))["status"],"OPEN_ANALYSIS")
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_motion_research(d)["status"],"LOCKED")
 def test_cannot_approve_open_research(self):
  d=brief(open_questions=["Verify observation"]);d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_approval_by_non_team_member_rejected(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"outsider","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_deterministic_hash(self):
  self.assertEqual(M.compile_motion_research(brief())["motion_research_sha256"],M.compile_motion_research(brief())["motion_research_sha256"])
 def test_duplicate_study_rejected(self):
  d=brief();d["studies"].append(study())
  with self.assertRaises(ValueError):M.compile_motion_research(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_motion_research({**brief(),"invented":1})
if __name__=="__main__":unittest.main()
