import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item059",Path(__file__).with_name("item_059_synopsis.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 return {"logline_package":{"item_id":"GEN-PROD-058","project_id":"P-1","logline_sha256":"logline-hash","logline":{"text":"A novice engineer must close a floodgate before dawn."},"approval_status":"NOT_APPROVED"},"synopsis_inputs":{"working_title":"The Last Gate","format":"Feature film","opening_situation":"Mara maintains flood sensors in a divided river town.","inciting_incident":"A storm reveals a breach below the old district.","act_one_turn":"Mara discovers the only gate map was split among rival families and commits to reunite it.","progressive_complications":"The council blocks evacuation; rising water separates the families and damages the sensor network.","midpoint_reversal":"Mara learns opening the gate will save the old district but flood the new one.","crisis":"Her sibling refuses to help unless Mara reveals the council's concealed risk assessment.","climax":"Mara broadcasts the evidence, wins a public decision and manually opens the gate while residents evacuate both districts.","resolution":"The town survives with losses; Mara and her sibling begin rebuilding trust and a shared flood plan.","character_arc":"Mara moves from private technical responsibility to accountable public leadership through a costly decision.","central_relationship_arc":"Mara and her sibling move from mistrust to conditional cooperation.","world_and_setting":"A contemporary river town with aging flood infrastructure and unequal political power.","complete_synopsis":"Mara maintains flood sensors in a divided river town. A storm reveals a breach below the old district. She seeks the gate map, which rival families hold in pieces. As the council blocks evacuation and water rises, Mara gathers the pieces. At the midpoint she learns opening the gate saves the old district but floods the new one. Her sibling demands disclosure of the council's concealed risk assessment. Mara broadcasts the evidence, secures a public decision and opens the gate while residents evacuate. The town survives with losses. Mara and her sibling begin rebuilding trust and establish a shared flood plan.","causal_links":[{"cause":"The storm exposes a breach","consequence":"Mara must locate the gate map","evidence_in_synopsis":"A storm reveals a breach; she seeks the gate map."},{"cause":"The map is split among rival families","consequence":"Mara must negotiate with them","evidence_in_synopsis":"She seeks the map, which rival families hold in pieces."},{"cause":"The midpoint reveals the cost of opening the gate","consequence":"Mara must disclose the risk and obtain a public decision","evidence_in_synopsis":"She learns opening saves one district but floods another; she broadcasts evidence and secures a decision."},{"cause":"Mara opens the gate","consequence":"The town survives with losses and begins a shared recovery","evidence_in_synopsis":"The town survives with losses; they establish a shared flood plan."}],"continuity_notes":"Confirm flood mechanics and the council's authority against the world bible.","ending_type":"Bittersweet resolution"},"author":"Writer A","reviewer":"Editor B"}
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(M.compile_synopsis(inputs())["synopsis_status"],"DRAFT_FOR_STORY_AND_EDITORIAL_REVIEW")
 def test_deterministic_hash(self):self.assertEqual(M.compile_synopsis(inputs())["synopsis_sha256"],M.compile_synopsis(inputs())["synopsis_sha256"])
 def test_project_link(self):self.assertEqual(M.compile_synopsis(inputs())["project_id"],"P-1")
 def test_upstream_hash_link(self):self.assertEqual(M.compile_synopsis(inputs())["upstream_logline_sha256"],"logline-hash")
 def test_complete_synopsis(self):self.assertIn("The town survives",M.compile_synopsis(inputs())["complete_synopsis"])
 def test_ending_present(self):self.assertIn("resolution",M.compile_synopsis(inputs())["story_structure"])
 def test_climax_present(self):self.assertTrue(M.compile_synopsis(inputs())["story_structure"]["climax"])
 def test_causal_links(self):self.assertGreaterEqual(len(M.compile_synopsis(inputs())["causal_links"]),3)
 def test_character_arc(self):self.assertIn("Mara",M.compile_synopsis(inputs())["character_arc"])
 def test_not_approved(self):self.assertEqual(M.compile_synopsis(inputs())["approval_status"],"NOT_APPROVED")
 def test_author(self):self.assertEqual(M.compile_synopsis(inputs())["author"],"Writer A")
 def test_reviewer(self):self.assertEqual(M.compile_synopsis(inputs())["independent_reviewer"],"Editor B")
 def test_same_reviewer_rejected(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_wrong_upstream_rejected(self):
  d=inputs();d["logline_package"]["item_id"]="GEN-PROD-057"
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_approved_upstream_rejected(self):
  d=inputs();d["logline_package"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_missing_climax(self):
  d=inputs();d["synopsis_inputs"]["climax"]=""
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_missing_resolution(self):
  d=inputs();d["synopsis_inputs"]["resolution"]=""
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_too_few_causal_links(self):
  d=inputs();d["synopsis_inputs"]["causal_links"]=d["synopsis_inputs"]["causal_links"][:2]
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_incomplete_causal_link(self):
  d=inputs();d["synopsis_inputs"]["causal_links"][0].pop("cause")
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_missing_complete_synopsis(self):
  d=inputs();d["synopsis_inputs"]["complete_synopsis"]=""
  with self.assertRaises(ValueError):M.compile_synopsis(d)
 def test_exact_input_contract(self):
  d=inputs();d["extra"]="unexpected"
  with self.assertRaises(ValueError):M.compile_synopsis(d)
if __name__=="__main__":unittest.main()
