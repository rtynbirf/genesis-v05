import json, tempfile, unittest
from pathlib import Path
from build_production_workplan import build_workplan

class WorkplanTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        gates={f"G{i}":{"status":"PASS" if i<5 else "NOT_STARTED","evidence":[],"signoff":None} for i in range(8)}
        self.pipeline=self.root/"pipeline.json"
        self.release=self.root/"release.json"
        self.pipeline.write_text(json.dumps({"schema":"genesis-production-pipeline","products":{"ep002":{"title":"Bubble","gates":gates}}}),encoding="utf-8")
        self.release.write_text(json.dumps({"approvals":{"science":"pending","safety":"pending","direction":"pending"},"deliverables":{"animatic":"not_created","master":"not_created"}}),encoding="utf-8")
    def tearDown(self): self.tmp.cleanup()
    def test_derives_blocked_next_gate_and_human_queue(self):
        r=build_workplan(self.pipeline,self.release,"ep002")
        self.assertEqual(r["next_stage"]["gate_id"],"G5")
        self.assertEqual(r["next_stage"]["status"],"BLOCKED")
        self.assertEqual(r["pending_approvals"],["direction","safety","science"])
        self.assertTrue(r["authority"]["no_execution_authority"])
        self.assertEqual(len(r["tasks"]),5)
    def test_rejects_unknown_product(self):
        with self.assertRaisesRegex(ValueError,"unknown product_id"):
            build_workplan(self.pipeline,self.release,"missing")
    def test_rejects_bad_gate_status(self):
        d=json.loads(self.pipeline.read_text()); d["products"]["ep002"]["gates"]["G5"]["status"]="APPROVED"
        self.pipeline.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"missing or invalid gate"):
            build_workplan(self.pipeline,self.release,"ep002")
if __name__=="__main__": unittest.main()
