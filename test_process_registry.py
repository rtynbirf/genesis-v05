import unittest

from process_registry import ProcessRegistry, RegistryError, default_core_path
from intent_runtime import IntentRuntime, builtin_handlers


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.reg = ProcessRegistry.load(default_core_path())

    def test_core_registry_loads(self):
        self.assertEqual(self.reg.profile, "CORE")
        self.assertIn("DEV.story", self.reg.processes)
        self.assertIn("G05", self.reg.gates)

    def test_validate_full_core_chain(self):
        plan = [
            "DEV.charter",
            "DEV.story",
            "PRE.storyboard",
            "PRE.animatic",
            "POST.master",
            "QC.report",
        ]
        result = self.reg.validate_plan(plan)
        self.assertTrue(result["ok"])
        self.assertIn("G14", result["gates"])

    def test_missing_dependency_fails(self):
        with self.assertRaisesRegex(RegistryError, "missing dependencies"):
            self.reg.validate_plan(["DEV.story"])

    def test_unknown_process_fails(self):
        with self.assertRaisesRegex(RegistryError, "unknown processes"):
            self.reg.validate_plan(["DEV.charter", "NO.such"])

    def test_intent_skeleton_executes(self):
        plan = ["DEV.charter", "DEV.story", "PRE.storyboard", "PRE.animatic"]
        intent = self.reg.intent_skeleton(plan, intent_id="core-smoke")
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["PRE.animatic"].content["gate"], "G05")

    def test_gate_decide_approved_with_evidence(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "gate-1",
            "objective": "charter then G01",
            "required_outputs": ["g01"],
            "tasks": [
                {
                    "task_id": "charter",
                    "capability": "core.emit",
                    "inputs": {"value": {"title": "Pilot", "kind": "project_charter"}},
                    "acceptance": {"type": "object", "required_keys": ["title"]},
                },
                {
                    "task_id": "g01",
                    "capability": "core.gate_decide",
                    "depends_on": ["charter"],
                    "inputs": {
                        "gate_id": "G01",
                        "decision": "APPROVED",
                        "evidence_map": {"project_charter": "charter"},
                        "required_evidence": ["project_charter"],
                        "decided_by": "qa-agent",
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind", "gate_id", "decision"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        decision = run.artifacts["g01"].content
        self.assertEqual(decision["decision"], "APPROVED")
        self.assertIn("project_charter", decision["evidence_hashes"])
        self.assertEqual(
            decision["evidence_hashes"]["project_charter"],
            run.artifacts["charter"].content_hash,
        )

    def test_gate_decide_approved_without_evidence_fails(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "gate-2",
            "objective": "bad approve",
            "required_outputs": ["g01"],
            "tasks": [
                {
                    "task_id": "g01",
                    "capability": "core.gate_decide",
                    "inputs": {
                        "gate_id": "G01",
                        "decision": "APPROVED",
                        "required_evidence": ["project_charter"],
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["g01"].status, "FAILED")
        self.assertEqual(run.verdict, "PARTIAL")

    def test_gate_decide_rejected_ok_without_evidence(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "gate-3",
            "objective": "reject",
            "required_outputs": ["g01"],
            "tasks": [
                {
                    "task_id": "g01",
                    "capability": "core.gate_decide",
                    "inputs": {
                        "gate_id": "G01",
                        "decision": "REJECTED",
                        "notes": "scope unclear",
                    },
                    "acceptance": {"type": "object", "required_keys": ["decision"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["g01"].content["decision"], "REJECTED")


if __name__ == "__main__":
    unittest.main()
