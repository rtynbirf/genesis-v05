import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item056",Path(__file__).with_name("item_056_conflict.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 return {"principal_thought_package":{"item_id":"GEN-PROD-055","project_id":"P-1","package_id":"THOUGHT-1","principal_thought_sha256":"abc","approval_status":"NOT_APPROVED"},"conflict_inputs":{"central_problem":"A community must choose between safety and freedom","external_conflict":"A flood barrier threatens the lower district","internal_conflict":"The protagonist fears responsibility","relational_conflict":"The protagonist and sibling disagree over evacuation","systemic_conflict":"The council excludes residents from decisions","protagonist_goal":"Open the old floodgate","opposing_force_goal":"Keep the floodgate sealed","incompatible_goals":"Opening saves one district but endangers another","stakes":"Lives, trust and the future of the town","escalation_pattern":"Each delay increases water pressure and distrust","irreversible_choice":"The protagonist publicly takes responsibility for opening it","resolution_constraint":"No solution can protect every district equally","conflict_type":"person-versus-system"},"author":"Writer A","reviewer":"Reviewer B"}
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(M.compile_conflict(inputs())["conflict_status"],"DRAFT_FOR_DRAMATIC_VALIDATION")
 def test_deterministic_hash(self):self.assertEqual(M.compile_conflict(inputs())["conflict_system_sha256"],M.compile_conflict(inputs())["conflict_system_sha256"])
 def test_project_link(self):self.assertEqual(M.compile_conflict(inputs())["project_id"],"P-1")
 def test_upstream_hash_link(self):self.assertEqual(M.compile_conflict(inputs())["principal_thought_sha256"],"abc")
 def test_problem_preserved(self):self.assertIn("community",M.compile_conflict(inputs())["central_problem"])
 def test_conflict_layers(self):self.assertEqual(set(M.compile_conflict(inputs())["conflict_system"]),{"external","internal","relational","systemic"})
 def test_goal_collision(self):self.assertNotEqual(M.compile_conflict(inputs())["goal_collision"]["protagonist_goal"],M.compile_conflict(inputs())["goal_collision"]["opposing_force_goal"])
 def test_stakes(self):self.assertIn("Lives",M.compile_conflict(inputs())["stakes"])
 def test_escalation(self):self.assertIn("delay",M.compile_conflict(inputs())["escalation_pattern"])
 def test_irreversible_choice(self):self.assertTrue(M.compile_conflict(inputs())["irreversible_choice"])
 def test_not_approved(self):self.assertEqual(M.compile_conflict(inputs())["approval_status"],"NOT_APPROVED")
 def test_distinct_reviewer(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_wrong_upstream(self):
  d=inputs();d["principal_thought_package"]["item_id"]="GEN-PROD-054"
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_same_goals_rejected(self):
  d=inputs();d["conflict_inputs"]["opposing_force_goal"]=d["conflict_inputs"]["protagonist_goal"]
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_goal_collision_explanation_required(self):
  d=inputs();d["conflict_inputs"]["incompatible_goals"]=d["conflict_inputs"]["protagonist_goal"]
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_missing_problem(self):
  d=inputs();d["conflict_inputs"]["central_problem"]=""
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_missing_stakes(self):
  d=inputs();d["conflict_inputs"]["stakes"]=""
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_missing_escalation(self):
  d=inputs();d["conflict_inputs"]["escalation_pattern"]=""
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_missing_resolution_constraint(self):
  d=inputs();d["conflict_inputs"]["resolution_constraint"]=""
  with self.assertRaises(ValueError):M.compile_conflict(d)
 def test_exact_contract(self):
  d=inputs();d["unexpected"]=True
  with self.assertRaises(ValueError):M.compile_conflict(d)
if __name__=="__main__":unittest.main()
