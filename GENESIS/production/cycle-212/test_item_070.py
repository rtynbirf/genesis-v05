import unittest
from item_070_story_structure import compile_story_structure,REQUIRED_GATES
def sample():
 team=["WRITER","PRODUCER"]
 beats=[{"beat_id":"B1","title":"Opening","description":"Establish the world","dramatic_function":"Setup","owner_id":"WRITER","estimated_minutes":10,"evidence_refs":["SYNTH-1"]},{"beat_id":"B2","title":"Crisis","description":"The conflict escalates","dramatic_function":"Turning point","owner_id":"WRITER","estimated_minutes":20,"evidence_refs":["SYNTH-2"]},{"beat_id":"B3","title":"Resolution","description":"Resolve the conflict","dramatic_function":"Payoff","owner_id":"WRITER","estimated_minutes":10,"evidence_refs":["SYNTH-3"]}]
 return {"project_id":"DEMO-070","work_title":"Synthetic story","concept_id":"C-01","structure_version":"0.1","structure_owner_id":"PRODUCER","prepared_on":"2026-01-01","team_member_ids":team,"acts":[{"act_id":"setup","purpose":"Establish premise","beats":[beats[0]]},{"act_id":"development","purpose":"Escalate conflict","beats":[beats[1]]},{"act_id":"resolution","purpose":"Resolve conflict","beats":[beats[2]]}],"character_arcs":[{"character_id":"HERO","starting_state":"Uncertain","ending_state":"Confident","change_description":"Learns to act","owner_id":"WRITER","beat_refs":["B1","B2","B3"]}],"causal_links":[{"from_beat_id":"B1","to_beat_id":"B2","causal_explanation":"The discovery triggers conflict"},{"from_beat_id":"B2","to_beat_id":"B3","causal_explanation":"The crisis forces a choice"}],"target_runtime_minutes":40,"gates":{k:"pass" for k in REQUIRED_GATES}}
class StoryStructure070Tests(unittest.TestCase):
 def test_ready(self):self.assertEqual(compile_story_structure(sample())["status"],"READY_FOR_HANDOFF")
 def test_exact_three_acts(self):
  p=sample();p["acts"].pop();self.assertTrue(compile_story_structure(p)["errors"])
 def test_required_act_names(self):
  p=sample();p["acts"][0]["act_id"]="other";self.assertTrue(compile_story_structure(p)["errors"])
 def test_nonempty_beats(self):
  p=sample();p["acts"][0]["beats"]=[];self.assertTrue(compile_story_structure(p)["errors"])
 def test_unique_beat_ids(self):
  p=sample();p["acts"][1]["beats"][0]["beat_id"]="B1";self.assertTrue(compile_story_structure(p)["errors"])
 def test_beat_owner(self):
  p=sample();p["acts"][0]["beats"][0]["owner_id"]="OUT";self.assertTrue(compile_story_structure(p)["errors"])
 def test_beat_evidence(self):
  p=sample();p["acts"][0]["beats"][0]["evidence_refs"]=[];self.assertTrue(compile_story_structure(p)["errors"])
 def test_positive_duration(self):
  p=sample();p["acts"][0]["beats"][0]["estimated_minutes"]=0;self.assertTrue(compile_story_structure(p)["errors"])
 def test_arc_required(self):
  p=sample();p["character_arcs"]=[];self.assertTrue(compile_story_structure(p)["errors"])
 def test_arc_refs_existing(self):
  p=sample();p["character_arcs"][0]["beat_refs"]=["NOPE"];self.assertTrue(compile_story_structure(p)["errors"])
 def test_arc_owner(self):
  p=sample();p["character_arcs"][0]["owner_id"]="OUT";self.assertTrue(compile_story_structure(p)["errors"])
 def test_causal_links_required(self):
  p=sample();p["causal_links"]=[];self.assertTrue(compile_story_structure(p)["errors"])
 def test_causal_link_unknown_beat(self):
  p=sample();p["causal_links"][0]["from_beat_id"]="NOPE";self.assertTrue(compile_story_structure(p)["errors"])
 def test_no_self_link(self):
  p=sample();p["causal_links"][0]["to_beat_id"]="B1";self.assertTrue(compile_story_structure(p)["errors"])
 def test_positive_target_runtime(self):
  p=sample();p["target_runtime_minutes"]=0;self.assertTrue(compile_story_structure(p)["errors"])
 def test_runtime_warning(self):
  p=sample();p["target_runtime_minutes"]=100;self.assertTrue(compile_story_structure(p)["warnings"])
 def test_gate_blocks_handoff(self):
  p=sample();p["gates"]["causal_continuity_reviewed"]="revise";self.assertEqual(compile_story_structure(p)["status"],"IN_DEVELOPMENT")
 def test_gate_enum(self):
  p=sample();p["gates"]["character_arcs_mapped"]="yes";self.assertTrue(compile_story_structure(p)["errors"])
 def test_hash_deterministic(self):self.assertEqual(compile_story_structure(sample())["structure_sha256"],compile_story_structure(sample())["structure_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_story_structure(p)["structure_sha256"];p["acts"][0]["beats"][0]["title"]="Changed";self.assertNotEqual(h,compile_story_structure(p)["structure_sha256"])
if __name__=="__main__":unittest.main()
