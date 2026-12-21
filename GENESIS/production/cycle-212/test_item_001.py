import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_001_format_classifier.py")
S=importlib.util.spec_from_file_location("item001",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
class T(unittest.TestCase):
 def test_explicit_type_preserved(self):
  r=M.classify({"work_type":"EDUCATIONAL_VIDEO","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5})
  self.assertEqual(r.work_type,"EDUCATIONAL_VIDEO");self.assertEqual(r.status,"READY_FOR_APPROVAL")
 def test_infer_education(self):
  r=M.classify({"primary_purpose":"EDUCATION","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5})
  self.assertEqual(r.work_type,"EDUCATIONAL_VIDEO")
 def test_series_missing_count(self):
  r=M.classify({"work_type":"ANIMATED_SERIES","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5})
  self.assertEqual(r.status,"NEEDS_INPUT")
 def test_episode_parent_required(self):
  r=M.classify({"is_episode":True,"production_medium":"ANIMATION_2D","distribution":["STREAMING"],"duration_minutes":7})
  self.assertIn("series_id родительского сериала.",r.required_followups)
 def test_conflict_warning(self):
  r=M.classify({"work_type":"FEATURE_ANIMATION","production_medium":"ANIMATION_3D","distribution":["CINEMA"],"duration_minutes":12})
  self.assertEqual(r.status,"NEEDS_REVIEW")
 def test_approval_locks(self):
  r=M.classify({"work_type":"EDUCATIONAL_VIDEO","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5,"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T12:00:00Z"}})
  self.assertEqual(r.status,"LOCKED")
 def test_blank_type_is_treated_as_unspecified(self):
  r=M.classify({"work_type":"   ","primary_purpose":"EDUCATION","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5})
  self.assertEqual(r.work_type,"EDUCATIONAL_VIDEO")
 def test_project_profile_controls_runtime_heuristic(self):
  r=M.classify({"production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":35,"feature_animation_min_minutes":30})
  self.assertEqual(r.work_type,"FEATURE_ANIMATION")
 def test_non_finite_duration_rejected(self):
  with self.assertRaises(ValueError):M.classify({"work_type":"OTHER","duration_minutes":float("nan")})
 def test_explicit_type_episode_contradiction_warns(self):
  r=M.classify({"work_type":"EDUCATIONAL_VIDEO","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5,"is_episode":True})
  self.assertEqual(r.status,"NEEDS_REVIEW")
 def test_invalid_approval_timestamp_does_not_lock(self):
  r=M.classify({"work_type":"EDUCATIONAL_VIDEO","production_medium":"ANIMATION_2D","distribution":["YOUTUBE"],"duration_minutes":5,"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"yesterday"}})
  self.assertNotEqual(r.status,"LOCKED")
 def test_bad_medium_rejected(self):
  with self.assertRaises(ValueError):M.classify({"work_type":"OTHER","production_medium":"MAGIC"})
 def test_negative_duration_rejected(self):
  with self.assertRaises(ValueError):M.classify({"work_type":"OTHER","duration_minutes":-1})
if __name__=="__main__":unittest.main()
