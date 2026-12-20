import unittest

from AAPS.runtime.engine import AAPSRuntime, PlanError


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.runtime = AAPSRuntime(
            capabilities={
                "make": lambda inputs: {"value": inputs.get("value", 1) + 1},
                "combine": lambda inputs: {"parents": inputs["dependency_artifacts"]},
            },
            verifiers={"has_value": lambda payload: "value" in payload},
        )

    def test_executes_dependency_order_and_emits_artifacts(self):
        result = self.runtime.run({
            "schema_version": "aaps.execution-plan.v1",
            "tasks": [
                {"id": "second", "capability": "combine", "depends_on": ["first"]},
                {"id": "first", "capability": "make", "inputs": {"value": 4},
                 "verifier": "has_value"},
            ],
        })
        self.assertEqual(result["accepted"], 2)
        self.assertEqual(result["failed"], 0)
        self.assertEqual(result["results"]["first"]["state"], "ACCEPTED")
        self.assertEqual(result["results"]["second"]["state"], "ACCEPTED")
        self.assertEqual([e["sequence"] for e in result["events"]],
                         list(range(1, len(result["events"]) + 1)))

    def test_rejects_cycles_before_execution(self):
        with self.assertRaises(PlanError):
            self.runtime.run({
                "schema_version": "aaps.execution-plan.v1",
                "tasks": [
                    {"id": "a", "capability": "make", "depends_on": ["b"]},
                    {"id": "b", "capability": "make", "depends_on": ["a"]},
                ],
            })
        self.assertEqual(self.runtime.events, [])

    def test_unknown_capability_fails_closed_and_blocks_descendants(self):
        result = self.runtime.run({
            "schema_version": "aaps.execution-plan.v1",
            "tasks": [
                {"id": "a", "capability": "not_registered"},
                {"id": "b", "capability": "make", "depends_on": ["a"]},
            ],
        })
        self.assertEqual(result["failed"], 1)
        self.assertEqual(result["blocked"], 1)

    def test_verifier_failure_prevents_artifact_acceptance(self):
        result = self.runtime.run({
            "schema_version": "aaps.execution-plan.v1",
            "tasks": [{"id": "a", "capability": "make", "verifier": "missing"}],
        })
        self.assertEqual(result["failed"], 1)
        self.assertIsNone(result["results"]["a"]["artifact"])

    def test_rejects_unknown_dependency(self):
        with self.assertRaises(PlanError):
            self.runtime.run({
                "schema_version": "aaps.execution-plan.v1",
                "tasks": [{"id": "a", "capability": "make", "depends_on": ["absent"]}],
            })


if __name__ == "__main__":
    unittest.main()
