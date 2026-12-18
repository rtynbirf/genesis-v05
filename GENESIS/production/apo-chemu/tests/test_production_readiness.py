import hashlib
import unittest
from production_readiness import build_plan, ContractError

def manifest():
    gates = {}
    for i in range(8):
        gates[f"G{i}"] = {"status":"PASS" if i < 2 else "NOT_STARTED",
                          "evidence":[f"evidence/G{i}.md"] if i < 2 else [],
                          "signoff":None}
    return {"schema":"genesis-production-pipeline","version":"test","products":{"ep":{"title":"Episode","gates":gates}}}

class ReadinessTests(unittest.TestCase):
    def test_builds_dependency_chain_without_dispatch(self):
        plan = build_plan(manifest(), manifest_sha256=hashlib.sha256(b"x").hexdigest())
        rows = plan["products"][0]["gates"]
        self.assertEqual(rows[0]["readiness"], "TECHNICAL_GATE_PASSED")
        self.assertEqual(rows[1]["depends_on"], ["G0"])
        self.assertEqual(rows[2]["readiness"], "READY_FOR_GATE_WORK")
        self.assertEqual(rows[3]["readiness"], "BLOCKED_BY_UPSTREAM_GATES")
        self.assertFalse(rows[0]["human_signoff_recorded"])
        self.assertFalse(rows[0]["stage_handoff_ready"])
        self.assertFalse(rows[0]["execution_authorized"])
        self.assertIsNone(rows[0]["duration"])
        self.assertFalse(plan["products"][0]["release_eligible"])

    def test_rejects_pass_without_evidence(self):
        data = manifest()
        data["products"]["ep"]["gates"]["G0"]["evidence"] = []
        with self.assertRaises(ContractError):
            build_plan(data, manifest_sha256=hashlib.sha256(b"x").hexdigest())

    def test_rejects_pass_after_skipped_gate(self):
        data = manifest()
        data["products"]["ep"]["gates"]["G0"]["status"] = "NOT_STARTED"
        data["products"]["ep"]["gates"]["G0"]["evidence"] = []
        data["products"]["ep"]["gates"]["G1"]["status"] = "PASS"
        data["products"]["ep"]["gates"]["G1"]["evidence"] = ["evidence/G1.md"]
        with self.assertRaises(ContractError):
            build_plan(data, manifest_sha256=hashlib.sha256(b"x").hexdigest())

    def test_release_requires_all_human_signoffs(self):
        data = manifest()
        gates = data["products"]["ep"]["gates"]
        for gate in gates.values():
            gate["status"] = "PASS"
            gate["evidence"] = ["evidence/verified.md"]
            gate["signoff"] = None
        plan = build_plan(data, manifest_sha256=hashlib.sha256(b"x").hexdigest())
        self.assertFalse(plan["products"][0]["release_eligible"])
        gates["G0"]["signoff"] = "director-approved"
        plan = build_plan(data, manifest_sha256=hashlib.sha256(b"x").hexdigest())
        self.assertFalse(plan["products"][0]["release_eligible"])
        for gate in gates.values():
            gate["signoff"] = "human-approved"
        plan = build_plan(data, manifest_sha256=hashlib.sha256(b"x").hexdigest())
        self.assertTrue(plan["products"][0]["release_eligible"])
        self.assertTrue(plan["products"][0]["gates"][0]["stage_handoff_ready"])
    def test_source_manifest_is_not_mutated(self):
        data = manifest()
        before = repr(data)
        build_plan(data, manifest_sha256=hashlib.sha256(b"x").hexdigest())
        self.assertEqual(repr(data), before)

if __name__ == "__main__":
    unittest.main()
