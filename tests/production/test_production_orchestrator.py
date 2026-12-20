import unittest
from GENESIS.production.production_orchestrator import STAGE_MODULES,run_stage,run_pipeline,run_cross_cutting_systems
class ProductionOrchestratorTests(unittest.TestCase):
 def test_all_71_stages_are_registered(self):
  self.assertEqual(len(STAGE_MODULES),71)
  self.assertEqual(sorted(STAGE_MODULES),list(range(1,72)))
 def test_stage_dispatch(self):
  result=run_stage(1,{})
  self.assertEqual(result["artifact_type"],"GENESIS_PROJECT_CHARTER")
  self.assertEqual(result["status"],"NEEDS_INPUT")
  self.assertEqual(len(result["validation_issues"]),30)
 def test_stage_specific_upstream_evidence_is_mandatory(self):
  with self.assertRaisesRegex(ValueError,"charter_sha256"):
   run_stage(2,{})
  result=run_stage(2,{},charter_sha256="a"*64)
  self.assertEqual(result["status"],"NEEDS_INPUT")
 def test_pipeline_reports_missing_stages(self):
  result=run_pipeline({})
  self.assertEqual(result["missing_stages"],list(range(1,72)))
  self.assertEqual(result["status"],"NEEDS_INPUT")
 def test_cross_cutting_is_separate(self):
  self.assertEqual(run_cross_cutting_systems({})["artifact_type"],"GENESIS_CROSS_CUTTING_SYSTEMS_PACKAGE")
if __name__=="__main__": unittest.main()

from pathlib import Path
import tempfile
from GENESIS.production.engine.artifact_registry import ArtifactRegistry
from GENESIS.production.engine.production_queue import Evidence, ProductionQueue, Status, WorkItem
from GENESIS.production.engine.production_state_store import ProductionStateStore
from GENESIS.production.engine.production_orchestrator import ProductionOrchestrator

class WorkerDispatchTests(unittest.TestCase):
 def setUp(self):
  self.queue=ProductionQueue([WorkItem("C14",14,"Storyboard","WP02")])
  self.registry=ArtifactRegistry()
  self.temp=tempfile.TemporaryDirectory()
  self.addCleanup(self.temp.cleanup)
  self.orchestrator=ProductionOrchestrator(self.queue,self.registry,ProductionStateStore(Path(self.temp.name)/"state.json"))
 def test_worker_result_is_accepted_and_published(self):
  def worker(item): return {"evidence":[Evidence("test","a"*64,"passed","commit-1")],"artifact_id":"board","content":b"approved","commit":"commit-1"}
  result=self.orchestrator.run_once("WP02",worker,reviewer="QA")
  self.assertEqual(result["status"],"ACCEPTED")
  self.assertEqual(self.registry.get("board")["producer"],"WP02")
 def test_worker_exception_is_recorded_and_requeued(self):
  def worker(item): raise RuntimeError("render failed")
  with self.assertRaisesRegex(RuntimeError,"render failed"): self.orchestrator.run_once("WP02",worker,reviewer="QA")
  self.assertEqual(self.queue.items["C14"].status,Status.READY)
 def test_unassigned_worker_gets_no_work(self):
  self.assertEqual(self.orchestrator.run_once("WP03",lambda item:{},reviewer="QA")["status"],"NO_WORK")
 def test_failed_evidence_never_publishes_artifact(self):
  def worker(item): return {"evidence":[Evidence("test","a"*64,"failed","commit-1")],"artifact_id":"bad","content":b"bad","commit":"commit-1"}
  result=self.orchestrator.run_once("WP02",worker,reviewer="QA")
  self.assertEqual(result["status"],Status.NEEDS_REVISION.value)
  self.assertEqual(self.registry.history("bad"),[])

 def test_missing_artifact_contract_does_not_accept_item(self):
  def worker(item): return {"evidence":[Evidence("test","a"*64,"passed","commit-1")],"artifact_id":"board"}
  with self.assertRaisesRegex(ValueError,"bytes content"): self.orchestrator.run_once("WP02",worker,reviewer="QA")
  self.assertEqual(self.queue.items["C14"].status,Status.READY)
  self.assertEqual(self.registry.history("board"),[])
 def test_publication_commit_must_match_evidence_before_acceptance(self):
  def worker(item): return {"evidence":[Evidence("test","a"*64,"passed","commit-1")],"artifact_id":"board","content":b"x","commit":"other"}
  with self.assertRaisesRegex(ValueError,"match passing evidence"): self.orchestrator.run_once("WP02",worker,reviewer="QA")
  self.assertEqual(self.queue.items["C14"].status,Status.READY)
  self.assertEqual(self.registry.history("board"),[])
