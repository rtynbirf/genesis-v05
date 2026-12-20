import hashlib, json, tempfile, unittest
from pathlib import Path
from commons_impact_dry_run import build_plan

class FakeGraph:
    def __init__(self, name): self.nodes=[]; self.edges=[]
    def add(self,node,**kw): self.nodes.append(node)
    def dep(self,a,b,**kw): self.edges.append((a,b))
    def makespan(self):
        raise AssertionError("read-only dependency planning must not calculate a schedule")

class FakeTaskgraph:
    TaskGraph=FakeGraph
    @staticmethod
    def kahn(g):
        return (["inspect", "map", "report"], [])

class DryRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.snapshot=self.root/"snapshot.json"; self.input=self.root/"input.json"
        self.snapshot.write_text(json.dumps({
          "schema":"aaps.genesis-integration-snapshot","mode":"read_only",
          "source":{"manifest_sha256":"a"*64,"ref":"test-sha"}
        }))
        snapsha=hashlib.sha256(self.snapshot.read_bytes()).hexdigest()
        self.input.write_text(json.dumps({
          "schema":"aaps.genesis-planning-input","schema_version":"0.1.0","mode":"read_only_proposal",
          "source":{"snapshot_sha256":snapsha,"manifest_sha256":"a"*64,
                    "gate_contract_path":"gates.md","gate_contract_sha256":"b"*64},
          "product_id":"demo",
          "task_states":[{"task_id":"inspect","source_status":"PASS"},
                         {"task_id":"map","source_status":"BLOCKED"},
                         {"task_id":"report","source_status":"NOT_STARTED"}],
          "graph":{"schema_version":"aaps.commons-taskgraph.v1",
            "tasks":[{"id":"inspect"},{"id":"map"},{"id":"report"}],
            "dependencies":[{"from":"inspect","to":"map"},{"from":"map","to":"report"}]}
        }))
    def tearDown(self): self.tmp.cleanup()
    def test_hash_bound_read_only_plan_has_no_schedule(self):
        r=build_plan(self.snapshot,self.input,taskgraph_module=FakeTaskgraph)
        self.assertEqual(r["planning"]["topological_order"],["inspect","map","report"])
        self.assertEqual(r["planning"]["source_task_states"][1]["source_status"],"BLOCKED")
        self.assertFalse(r["planning"]["scheduling_enabled"])
        self.assertIsNone(r["planning"]["critical_path"])
        self.assertTrue(r["authority"]["no_task_execution"])
    def test_rejects_snapshot_hash_mismatch(self):
        d=json.loads(self.input.read_text()); d["source"]["snapshot_sha256"]="0"*64
        self.input.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"exact snapshot"): build_plan(self.snapshot,self.input,taskgraph_module=FakeTaskgraph)
    def test_rejects_non_read_only_snapshot(self):
        d=json.loads(self.snapshot.read_text()); d["mode"]="write"
        self.snapshot.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"read-only"): build_plan(self.snapshot,self.input,taskgraph_module=FakeTaskgraph)
    def test_rejects_incomplete_task_state_coverage(self):
        d=json.loads(self.input.read_text()); d["task_states"].pop()
        self.input.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"cover every graph task"): build_plan(self.snapshot,self.input,taskgraph_module=FakeTaskgraph)
if __name__=="__main__": unittest.main()
