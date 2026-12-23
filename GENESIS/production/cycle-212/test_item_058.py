import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item058",Path(__file__).with_name("item_058_logline.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 return {"differentiation_package":{"item_id":"GEN-PROD-057","project_id":"P-1","differentiation_sha256":"diff-hash","approval_status":"NOT_APPROVED"},"logline_inputs":{"protagonist":"Mara","protagonist_identity_or_role":"A novice flood engineer","inciting_incident":"A storm exposes a hidden breach beneath the city","concrete_goal":"Reach and close the old floodgate","opposing_force":"A council that refuses to evacuate the lower district","stakes_if_failed":"Thousands may be trapped by rising water","time_pressure_or_constraint":"The tide peaks before dawn","distinctive_hook":"The only map is divided among rival families","genre_or_tone":"Environmental thriller with intimate family drama","logline_text":"When a storm exposes a hidden breach, a novice flood engineer must unite rival families to reach the old floodgate before dawn, or thousands will be trapped by the rising tide.","alternate_loglines":["A second concise version of the same story promise."],"intended_audience":"Adult thriller audience","adaptation_notes":"Keep the flood mechanics plausible and the family conflict central."},"author":"Writer A","reviewer":"Editor B"}
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(M.compile_logline(inputs())["logline_status"],"DRAFT_FOR_EDITORIAL_REVIEW")
 def test_deterministic_hash(self):self.assertEqual(M.compile_logline(inputs())["logline_sha256"],M.compile_logline(inputs())["logline_sha256"])
 def test_upstream_hash_link(self):self.assertEqual(M.compile_logline(inputs())["upstream_differentiation_sha256"],"diff-hash")
 def test_project_link(self):self.assertEqual(M.compile_logline(inputs())["project_id"],"P-1")
 def test_primary_text(self):self.assertIn("novice flood engineer",M.compile_logline(inputs())["logline"]["text"])
 def test_alternates(self):self.assertEqual(len(M.compile_logline(inputs())["alternate_loglines"]),1)
 def test_approval_not_automatic(self):self.assertEqual(M.compile_logline(inputs())["approval_status"],"NOT_APPROVED")
 def test_completeness_checks(self):self.assertTrue(all(M.compile_logline(inputs())["completeness_checks"].values()))
 def test_author_recorded(self):self.assertEqual(M.compile_logline(inputs())["author"],"Writer A")
 def test_reviewer_recorded(self):self.assertEqual(M.compile_logline(inputs())["independent_reviewer"],"Editor B")
 def test_same_reviewer_rejected(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_wrong_upstream_rejected(self):
  d=inputs();d["differentiation_package"]["item_id"]="GEN-PROD-056"
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_approved_upstream_rejected(self):
  d=inputs();d["differentiation_package"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_missing_protagonist(self):
  d=inputs();d["logline_inputs"]["protagonist"]=""
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_missing_inciting_incident(self):
  d=inputs();d["logline_inputs"]["inciting_incident"]=""
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_missing_goal(self):
  d=inputs();d["logline_inputs"]["concrete_goal"]=""
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_missing_opposition(self):
  d=inputs();d["logline_inputs"]["opposing_force"]=""
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_missing_stakes(self):
  d=inputs();d["logline_inputs"]["stakes_if_failed"]=""
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_duplicate_alternates(self):
  d=inputs();d["logline_inputs"]["alternate_loglines"]=["Same","same"]
  with self.assertRaises(ValueError):M.compile_logline(d)
 def test_primary_not_repeated_as_alternate(self):
  d=inputs();d["logline_inputs"]["alternate_loglines"]=[d["logline_inputs"]["logline_text"]]
  with self.assertRaises(ValueError):M.compile_logline(d)
if __name__=="__main__":unittest.main()
