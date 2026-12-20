import hashlib, json, tempfile, unittest
from pathlib import Path
from commons_impact_dry_run import build_plan

GATES=[f"G{i}" for i in range(8)]
IDS=[f"demo/{gate}" for gate in GATES]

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
        return (IDS, [])

class DryRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.snapshot=self.root/"snapshot.json"; self.input=self.root/"input.json"; self.contract=self.root/"gates.md"
        self.contract.write_text("Порядок ворот последовательный; G0-G7.",encoding="utf-8")
        self.gates=[{"gate_id":gate,"status":"PASS" if i<6 else ("BLOCKED" if i==6 else "NOT_STARTED")}
                    for i,gate in enumerate(GATES)]
        self.snapshot.write_text(json.dumps({
          "schema":"aaps.genesis-integration-snapshot","mode":"read_only",
          "source":{"manifest_sha256":"a"*64,"manifest_path":"manifest.json","ref":"test-sha"},
          "observation":{"products":[{"product_id":"demo","gates":self.gates}]}
        }))
        snapsha=hashlib.sha256(self.snapshot.read_bytes()).hexdigest()
        contractsha=hashlib.sha256(self.contract.read_bytes()).hexdigest()
        self.input.write_text(json.dumps({
          "schema":"aaps.genesis-planning-input","schema_version":"0.1.0","mode":"read_only_proposal",
          "source":{"snapshot_sha256":snapsha,"manifest_sha256":"a"*64,
                    "manifest_path":"manifest.json","genesis_source_ref":"test-sha",
                    "gate_contract_path":"gates.md","gate_contract_sha256":contractsha},
          "product_id":"demo",
          "task_states":[{"task_id":f"demo/{gate['gate_id']}","source_status":gate["status"]} for gate in self.gates],
          "graph":{"schema_version":"aaps.commons-taskgraph.v1",
            "tasks":[{"id":task_id} for task_id in IDS],
            "dependencies":[{"from":IDS[i],"to":IDS[i+1]} for i in range(7)]}
        }))
    def tearDown(self): self.tmp.cleanup()
    def test_hash_bound_read_only_plan_has_no_schedule(self):
        r=build_plan(self.snapshot,self.input,self.contract,gate_contract_ref="gates.md",taskgraph_module=FakeTaskgraph)
        self.assertEqual(r["planning"]["topological_order"],IDS)
        self.assertEqual(r["planning"]["source_task_states"][6]["source_status"],"BLOCKED")
        self.assertFalse(r["planning"]["scheduling_enabled"])
        self.assertIsNone(r["planning"]["critical_path"])
        self.assertTrue(r["authority"]["no_task_execution"])
        self.assertTrue(r["authority"]["source_statuses_verified_against_snapshot"])
    def test_rejects_snapshot_hash_mismatch(self):
        d=json.loads(self.input.read_text()); d["source"]["snapshot_sha256"]="0"*64
        self.input.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"exact snapshot"): build_plan(self.snapshot,self.input,self.contract,gate_contract_ref="gates.md",taskgraph_module=FakeTaskgraph)
    def test_rejects_non_read_only_snapshot(self):
        d=json.loads(self.snapshot.read_text()); d["mode"]="write"
        self.snapshot.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"read-only"): build_plan(self.snapshot,self.input,self.contract,gate_contract_ref="gates.md",taskgraph_module=FakeTaskgraph)
    def test_rejects_tampered_source_gate_state(self):
        d=json.loads(self.input.read_text()); d["task_states"][6]["source_status"]="PASS"
        self.input.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"differ from the source GENESIS snapshot"):
            build_plan(self.snapshot,self.input,self.contract,gate_contract_ref="gates.md",taskgraph_module=FakeTaskgraph)
    def test_rejects_tampered_dependency_edges(self):
        d=json.loads(self.input.read_text()); d["graph"]["dependencies"][0]["to"]="demo/G7"
        self.input.write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,"dependencies do not match"):
            build_plan(self.snapshot,self.input,self.contract,gate_contract_ref="gates.md",taskgraph_module=FakeTaskgraph)
    def test_rejects_gate_contract_hash_mismatch(self):
        self.contract.write_text(self.contract.read_text()+" ")
        with self.assertRaisesRegex(ValueError,"exact gate contract"):
            build_plan(self.snapshot,self.input,self.contract,gate_contract_ref="gates.md",taskgraph_module=FakeTaskgraph)
if __name__=="__main__": unittest.main()
