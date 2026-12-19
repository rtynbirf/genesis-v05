import unittest
from GENESIS.production.production_orchestrator import STAGE_MODULES,run_stage,run_pipeline,run_cross_cutting_systems
class ProductionOrchestratorTests(unittest.TestCase):
 def test_all_71_stages_are_registered(self):
  self.assertEqual(len(STAGE_MODULES),71)
  self.assertEqual(sorted(STAGE_MODULES),list(range(1,72)))
 def test_stage_dispatch(self):
  payload={"project_charter":{"artifact_id":"charter","uri":"project/charter","description":"Approved project charter","version":"1"}}
  result=run_stage(1,payload,upstream_sha256="a"*64)
  self.assertEqual(result["artifact_type"],"GENESIS_STAGE_1_PACKAGE")
  self.assertEqual(result["validation_issues"],[])
 def test_pipeline_reports_missing_stages(self):
  result=run_pipeline({})
  self.assertEqual(result["missing_stages"],list(range(1,72)))
  self.assertEqual(result["status"],"NEEDS_INPUT")
 def test_cross_cutting_is_separate(self):
  self.assertEqual(run_cross_cutting_systems({})["artifact_type"],"GENESIS_CROSS_CUTTING_SYSTEMS_PACKAGE")
if __name__=="__main__": unittest.main()
