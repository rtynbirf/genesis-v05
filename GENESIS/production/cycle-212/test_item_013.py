import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_013_series_plan.py");S=importlib.util.spec_from_file_location("item013",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
BASE={"series_plan":{"is_series":True,"season_count":2,"episodes_per_season":[{"season":1,"episode_count":8},{"season":2,"episode_count":10}],"target_episode_runtime_seconds":720,"season_arcs_defined":True,"episode_structure_defined":True,"release_strategy":"Weekly release","rationale":"Two complete story arcs with sufficient production capacity.","audience_and_platform_reviewed":True,"continuity_reviewed":True}}
class SeriesPlanTests(unittest.TestCase):
 def test_complete_series_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_total_episodes(self):self.assertEqual(M.classify(BASE).total_episode_count,18)
 def test_non_series_ready(self):self.assertEqual(M.classify({"series_plan":{"is_series":False}}).status,"READY_FOR_APPROVAL")
 def test_missing_season_count_needs_input(self):
  b={"series_plan":{**BASE["series_plan"],"season_count":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_duplicate_season_rejected(self):
  b={"series_plan":{**BASE["series_plan"],"episodes_per_season":[{"season":1,"episode_count":8},{"season":1,"episode_count":10}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_gapped_season_number_rejected(self):
  b={"series_plan":{**BASE["series_plan"],"episodes_per_season":[{"season":1,"episode_count":8},{"season":3,"episode_count":10}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_count_mismatch_rejected(self):
  b={"series_plan":{**BASE["series_plan"],"season_count":3}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_zero_episodes_rejected(self):
  b={"series_plan":{**BASE["series_plan"],"episodes_per_season":[{"season":1,"episode_count":0}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_arcs_required(self):
  b={"series_plan":{**BASE["series_plan"],"season_arcs_defined":False}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_release_strategy_required(self):
  b={"series_plan":{**BASE["series_plan"],"release_strategy":None}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_approval_locks(self):
  b={"series_plan":{**BASE["series_plan"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
if __name__=="__main__":unittest.main()
