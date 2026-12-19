import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_012_runtime.py");S=importlib.util.spec_from_file_location("item012",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
BASE={"runtime":{"target_seconds":260,"minimum_seconds":240,"maximum_seconds":280,"tolerance_seconds":2,"frame_rate":24,"planned_segments":[{"name":"opening","duration_seconds":20},{"name":"story","duration_seconds":220},{"name":"credits","duration_seconds":20}],"runtime_basis":"Short educational film, paced for its intended audience.","platform_constraints_reviewed":True,"pacing_reviewed":True}}
class RuntimeTests(unittest.TestCase):
 def test_exact_runtime_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_missing_target_needs_input(self):
  b={"runtime":{**BASE["runtime"],"target_seconds":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_segment_sum(self):self.assertEqual(M.classify(BASE).planned_total_seconds,260)
 def test_difference_calculated(self):
  b={"runtime":{**BASE["runtime"],"planned_segments":[{"name":"whole","duration_seconds":250}]}}
  self.assertEqual(M.classify(b).difference_seconds,-10)
 def test_tolerance_warning(self):
  b={"runtime":{**BASE["runtime"],"planned_segments":[{"name":"whole","duration_seconds":250}]}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_invalid_zero_duration_rejected(self):
  b={"runtime":{**BASE["runtime"],"planned_segments":[{"name":"opening","duration_seconds":0}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_minimum_greater_than_maximum_rejected(self):
  b={"runtime":{**BASE["runtime"],"minimum_seconds":300,"maximum_seconds":200}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_platform_review_required(self):
  b={"runtime":{**BASE["runtime"],"platform_constraints_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_pacing_review_required(self):
  b={"runtime":{**BASE["runtime"],"pacing_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_valid_approval_locks(self):
  b={"runtime":{**BASE["runtime"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
