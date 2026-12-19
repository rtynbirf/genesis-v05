import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item040",Path(__file__).with_name("item_040_audio_references.py"))
M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def tech():
 return {"duration":"02:34","sample_rate":"48 kHz","channels":"Stereo","tempo_bpm":92,"mood":["Tense","Reflective"],"instrumentation":["Prepared piano","Low strings"],"sonic_tags":["Warm","Textural"]}
def source(**kw):
 d={"source_id":"S1","title":"Illustrative score cue","creator":"Composer Example","work_title":"Cue Study","source_url":"https://example.org/audio-reference","source_type":"publisher_catalogue","kind":"music","date_created":"2025","access_status":"available","accessed_at":"2026-12-20","composition_rights":"licensed","recording_rights":"licensed","composition_license":"Composition sync license record on file","recording_license":"Master use license record on file","composition_attribution":"Composer Example","recording_attribution":"Label Example","permitted_uses":["internal_research","temp_track","edit_reference"],"territory":"Worldwide","expiry_date":"2027-12-31","restrictions":["Final score use requires separate approval"],"technical_profile":tech(),"relevance_note":"Reference for restrained rhythmic tension","reviewer_id":"researcher","owner_id":"producer"}
 d.update(kw);return d
def reference(**kw):
 d={"reference_id":"A1","source_id":"S1","purpose":"Explore restrained rhythmic tension","intended_use":"edit_reference","emotional_function":"Build anticipation without overpowering dialogue","learn_from":["Sparse rhythmic motif","Gradual dynamic build"],"avoid_copying":["Exact melody","Distinctive orchestration"],"adaptation_notes":"Create an original motif with different melodic contour and instrumentation.","use_status":"approved_use"}
 d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-AUDIO-001","review_completed":True,"team_member_ids":["researcher","producer"],"context":{"format":"Animated short","sound_direction":"Organic, intimate and textural","intended_uses":["Temp edit","Original score development"],"delivery_formats":["Stereo master","Festival DCP"]},"sources":[source()],"references":[reference()],"open_questions":[]}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_complete_ready(self):self.assertEqual(M.compile_audio_references(brief())["status"],"READY_FOR_APPROVAL")
 def test_unreviewed_needs_input(self):self.assertEqual(M.compile_audio_references(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_missing_sources_needs_input(self):self.assertEqual(M.compile_audio_references(brief(sources=[]))["status"],"NEEDS_INPUT")
 def test_missing_references_needs_input(self):self.assertEqual(M.compile_audio_references(brief(references=[]))["status"],"NEEDS_INPUT")
 def test_music_requires_composition_rights(self):
  d=brief();d["sources"][0]["composition_rights"]="not_applicable"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_music_requires_recording_rights(self):
  d=brief();d["sources"][0]["recording_rights"]="not_applicable"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_unknown_composition_rights_blocks(self):
  d=brief();d["sources"][0].update(composition_rights="unknown",composition_license="")
  d["sources"][0]["permitted_uses"]=["internal_research"]
  self.assertEqual(M.compile_audio_references(d)["status"],"NEEDS_INPUT")
 def test_unknown_recording_rights_blocks(self):
  d=brief();d["sources"][0].update(recording_rights="permission_pending",recording_license="")
  d["sources"][0]["permitted_uses"]=["internal_research"]
  self.assertEqual(M.compile_audio_references(d)["status"],"NEEDS_INPUT")
 def test_unresolved_rights_cannot_allow_temp_track(self):
  d=brief();d["sources"][0].update(recording_rights="unknown",recording_license="")
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_restricted_rights_blocks_dossier(self):
  d=brief();d["sources"][0].update(recording_rights="restricted",recording_license="",permitted_uses=[])
  self.assertEqual(M.compile_audio_references(d)["status"],"NEEDS_INPUT")
 def test_restricted_rights_cannot_allow_internal_use(self):
  d=brief();d["sources"][0].update(recording_rights="restricted",recording_license="",permitted_uses=["internal_research"])
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_non_music_composition_rights_not_applicable(self):
  d=brief();d["sources"][0].update(kind="sound_effect",composition_rights="not_applicable",composition_license="",composition_attribution="Not a musical composition")
  self.assertEqual(M.compile_audio_references(d)["status"],"READY_FOR_APPROVAL")
 def test_composition_license_required_separately(self):
  d=brief();d["sources"][0]["composition_license"]=""
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_recording_license_required_separately(self):
  d=brief();d["sources"][0]["recording_license"]=""
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_absolute_url_required(self):
  d=brief();d["sources"][0]["source_url"]="https://"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_reviewer_must_be_team(self):
  d=brief();d["sources"][0]["reviewer_id"]="outsider"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_owner_must_be_team(self):
  d=brief();d["sources"][0]["owner_id"]="outsider"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_invalid_kind(self):
  d=brief();d["sources"][0]["kind"]="unknown"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_invalid_tempo(self):
  d=brief();d["sources"][0]["technical_profile"]["tempo_bpm"]=0
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_missing_technical_profile_field(self):
  d=brief();del d["sources"][0]["technical_profile"]["channels"]
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_unknown_source_reference(self):
  d=brief();d["references"][0]["source_id"]="missing"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_duplicate_source(self):
  d=brief();d["sources"].append(source())
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_duplicate_reference(self):
  d=brief();d["references"].append(reference())
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_learn_and_avoid_must_be_distinct(self):
  d=brief();d["references"][0]["avoid_copying"]=["Sparse rhythmic motif"]
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_candidate_keeps_analysis_open(self):
  d=brief();d["references"][0]["use_status"]="production_candidate"
  self.assertEqual(M.compile_audio_references(d)["status"],"OPEN_ANALYSIS")
 def test_open_question_keeps_analysis_open(self):
  self.assertEqual(M.compile_audio_references(brief(open_questions=["Confirm final-score rights"]))["status"],"OPEN_ANALYSIS")
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_audio_references(d)["status"],"LOCKED")
 def test_cannot_approve_open_dossier(self):
  d=brief(open_questions=["Confirm sync rights"]);d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_audio_references(brief(extra=True))
 def test_deterministic_hash(self):
  self.assertEqual(M.compile_audio_references(brief())["audio_reference_sha256"],M.compile_audio_references(brief())["audio_reference_sha256"])

 def test_reference_intended_use_must_be_permitted(self):
  d=brief();d["references"][0]["intended_use"]="distribution"
  with self.assertRaises(ValueError):M.compile_audio_references(d)
 def test_invalid_reference_intended_use(self):
  d=brief();d["references"][0]["intended_use"]="unrestricted"
  with self.assertRaises(ValueError):M.compile_audio_references(d)

 def test_unavailable_source_blocks_dossier(self):
  d=brief();d["sources"][0].update(access_status="unavailable",permitted_uses=["internal_research"])
  d["references"][0].update(intended_use="internal_research",use_status="research_only")
  self.assertEqual(M.compile_audio_references(d)["status"],"NEEDS_INPUT")
 def test_unavailable_source_cannot_be_approved_for_use(self):
  d=brief();d["sources"][0].update(access_status="restricted",permitted_uses=["internal_research"])
  d["references"][0].update(intended_use="internal_research",use_status="approved_use")
  with self.assertRaises(ValueError):M.compile_audio_references(d)
if __name__=="__main__":unittest.main()
