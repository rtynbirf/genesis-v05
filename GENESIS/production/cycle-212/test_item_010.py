import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_010_emotional_impact.py");S=importlib.util.spec_from_file_location("item010",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
BASE={"emotional_impact":{"primary_emotional_goal":"wonder","secondary_emotions":["joy","curiosity"],"emotional_journey":[{"phase":"opening","emotion":"curiosity","story_trigger":"An unusual object appears"},{"phase":"discovery","emotion":"wonder","story_trigger":"The object reveals a hidden natural pattern"},{"phase":"ending","emotion":"hope","story_trigger":"The characters use what they learned"}],"intended_audience_response":"Feel curious, delighted and encouraged to explore.","age_suitability_reviewed":True,"intensity_reviewed":True,"accessibility_reviewed":True,"measurement_plan":"Review by child-development expert and moderated audience observation."}}
class EmotionalImpactTests(unittest.TestCase):
 def test_complete_record_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_empty_record_needs_input(self):self.assertEqual(M.classify({"emotional_impact":{}}).status,"NEEDS_INPUT")
 def test_invalid_emotion_rejected(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"primary_emotional_goal":"rage"}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_duplicate_secondary_rejected(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"secondary_emotions":["joy","joy"]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_primary_not_secondary(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"secondary_emotions":["wonder"]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_journey_requires_trigger(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"emotional_journey":[{"phase":"opening","emotion":"wonder"}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_age_review_required(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"age_suitability_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_intensity_review_required(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"intensity_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_accessibility_review_required(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"accessibility_reviewed":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_measurement_plan_required(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"measurement_plan":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_valid_approval_locks(self):
  b={"emotional_impact":{**BASE["emotional_impact"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
