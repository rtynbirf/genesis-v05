import unittest
from item_051_initial_idea_generator import compile_dossier
def idea(i,status="candidate"):
 return {"id":i,"title":"Idea "+i,"logline":"A concise premise","core_premise":"A distinct story premise","audience_appeal":"Emotional connection","visual_direction":"Graphic visual language","feasibility_notes":"Prototype required","risks":["Schedule"],"research_links":["F-1"],"status":status}
def sample():
 return {"project_id":"DEMO-051","research_package_id":"RP-050","creative_brief":"Create an original short film","target_audience":"Family audience","prepared_on":"2026-01-01","facilitator_id":"CREATIVE","team_member_ids":["CREATIVE","PRODUCER"],"constraints":["Rights-cleared assets"],"ideas":[idea("A"),idea("B"),idea("C","shortlisted")]}
class InitialIdeas051Tests(unittest.TestCase):
 def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"IDEAS_READY_FOR_REVIEW")
 def test_select(self):
  p=sample();p["ideas"][0]["status"]="selected";p["selection"]={"approved_by":"CREATIVE","decision_ref":"DEC-51"};self.assertEqual(compile_dossier(p)["status"],"IDEA_SELECTED")
 def test_selected_needs_approval(self):
  p=sample();p["ideas"][0]["status"]="selected";self.assertTrue(compile_dossier(p)["errors"])
 def test_only_one_selected(self):
  p=sample();p["ideas"][0]["status"]="selected";p["ideas"][1]["status"]="selected";self.assertTrue(compile_dossier(p)["errors"])
 def test_duplicate_ids(self):
  p=sample();p["ideas"][1]["id"]="A";self.assertTrue(compile_dossier(p)["errors"])
 def test_required_idea_field(self):
  p=sample();p["ideas"][0]["logline"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_invalid_status(self):
  p=sample();p["ideas"][0]["status"]="maybe";self.assertTrue(compile_dossier(p)["errors"])
 def test_less_than_three_warning(self):
  p=sample();p["ideas"]=p["ideas"][:2];self.assertTrue(compile_dossier(p)["warnings"])
 def test_no_shortlist_warning(self):
  p=sample();p["ideas"]=[idea("A"),idea("B"),idea("C")];self.assertTrue(compile_dossier(p)["warnings"])
 def test_facilitator_membership(self):
  p=sample();p["facilitator_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_missing_research_package(self):
  p=sample();p["research_package_id"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_risks(self):
  p=sample();p["ideas"][0]["risks"]="none";self.assertTrue(compile_dossier(p)["errors"])
 def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["idea_set_sha256"],compile_dossier(sample())["idea_set_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["idea_set_sha256"];p["ideas"][0]["title"]="Changed";self.assertNotEqual(h,compile_dossier(p)["idea_set_sha256"])
if __name__=="__main__": unittest.main()
