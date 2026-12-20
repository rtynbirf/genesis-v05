import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item060",Path(__file__).with_name("item_060_concept_variants.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def variant(i,p):
 return {"variant_id":f"V{i}","working_title":f"Concept {i}","core_premise":p,"central_idea":f"Idea {i}","theme_expression":f"Theme {i}","protagonist":f"Hero {i}","protagonist_goal":f"Goal {i}","opposing_force":f"Opposition {i}","central_conflict":f"Conflict {i}","world_and_setting":f"World {i}","distinctive_mechanism":f"Mechanism {i}","emotional_promise":f"Emotion {i}","visual_promise":f"Visual {i}","logline":f"Logline {i}","story_direction":f"Direction {i}","ending_direction":f"Ending {i}","tradeoffs":f"Tradeoffs {i}","departure_from_source":f"Departure {i}"}
def inputs():
 return {"synopsis_package":{"item_id":"GEN-PROD-059","project_id":"P-1","synopsis_sha256":"synopsis-hash","working_title":"The Last Gate","approval_status":"NOT_APPROVED"},"variant_brief":{"creative_goal":"Explore three ways to dramatize a flood crisis","non_negotiable_elements":"Divided river town and ethical choice","permitted_change_space":"Genre, protagonist, setting and ending","target_audience":"Adult audience","format":"Feature film","constraints":"No unsupported technical claims","variant_count_rationale":"Three distinct dramatic engines"},"variants":[variant(1,"A novice engineer unites rival families to open a floodgate."),variant(2,"A radio host discovers the town flood warning system is silenced."),variant(3,"Two estranged siblings evacuate a floating market before a river changes course.")],"author":"Writer A","reviewer":"Editor B"}
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(M.compile_concept_variants(inputs())["variant_count"],3)
 def test_deterministic_hash(self):self.assertEqual(M.compile_concept_variants(inputs())["variants_sha256"],M.compile_concept_variants(inputs())["variants_sha256"])
 def test_upstream_hash(self):self.assertEqual(M.compile_concept_variants(inputs())["upstream_synopsis_sha256"],"synopsis-hash")
 def test_project_link(self):self.assertEqual(M.compile_concept_variants(inputs())["project_id"],"P-1")
 def test_no_automatic_selection(self):self.assertEqual(M.compile_concept_variants(inputs())["selection_status"],"NOT_SELECTED")
 def test_not_approved(self):self.assertEqual(M.compile_concept_variants(inputs())["approval_status"],"NOT_APPROVED")
 def test_sorted(self):self.assertEqual([x["variant_id"] for x in M.compile_concept_variants(inputs())["variants"]],["V1","V2","V3"])
 def test_all_preserved(self):self.assertEqual(len(M.compile_concept_variants(inputs())["variants"]),3)
 def test_distinct_premises(self):self.assertEqual(len({x["core_premise"] for x in M.compile_concept_variants(inputs())["variants"]}),3)
 def test_dimensions(self):self.assertIn("visual promise",M.compile_concept_variants(inputs())["comparison_dimensions"])
 def test_author(self):self.assertEqual(M.compile_concept_variants(inputs())["author"],"Writer A")
 def test_reviewer(self):self.assertEqual(M.compile_concept_variants(inputs())["independent_reviewer"],"Editor B")
 def test_same_reviewer(self):
  d=inputs();d["reviewer"]="Writer A"
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_wrong_upstream(self):
  d=inputs();d["synopsis_package"]["item_id"]="GEN-PROD-058"
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_approved_upstream(self):
  d=inputs();d["synopsis_package"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_two_variants(self):
  d=inputs();d["variants"]=d["variants"][:2]
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_duplicate_ids(self):
  d=inputs();d["variants"][1]["variant_id"]="V1"
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_duplicate_premise(self):
  d=inputs();d["variants"][1]["core_premise"]=d["variants"][0]["core_premise"]
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_missing_visual_promise(self):
  d=inputs();d["variants"][0]["visual_promise"]=""
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_missing_goal(self):
  d=inputs();d["variants"][0]["protagonist_goal"]=""
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
 def test_extra_field(self):
  d=inputs();d["extra"]="unexpected"
  with self.assertRaises(ValueError):M.compile_concept_variants(d)
if __name__=="__main__":unittest.main()
