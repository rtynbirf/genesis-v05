import tempfile
import unittest
from pathlib import Path

from intent_runtime import IntentError, IntentRuntime, validate_intent


def sample():
    return {
        "schema_version": "genesis.intent.v1",
        "intent_id": "demo-001",
        "objective": "produce a verified artifact",
        "tasks": [
            {"id": "source", "capability": "make_source", "input": {"value": "hello"}},
            {"id": "package", "capability": "package", "depends_on": ["source"]},
        ],
    }


class RuntimeTests(unittest.TestCase):
    def test_topological_order_and_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            runtime = IntentRuntime(tmp)
            result = runtime.run(sample(), {
                "make_source": lambda x: {"text": x["value"]},
                "package": lambda x: {"bundle": x["dependency_artifacts"]},
            })
            self.assertEqual(result["status"], "ACCEPTED")
            self.assertEqual(result["tasks"]["source"]["status"], "ACCEPTED")
            self.assertEqual(result["tasks"]["package"]["status"], "ACCEPTED")

    def test_resume_does_not_repeat_accepted_handler(self):
        with tempfile.TemporaryDirectory() as tmp:
            runtime = IntentRuntime(tmp)
            calls = {"n": 0}
            def source(_):
                calls["n"] += 1
                return {"ok": True}
            runtime.run(sample(), {"make_source": source, "package": lambda x: {"ok": True}})
            runtime.run(sample(), {"make_source": source, "package": lambda x: {"ok": True}})
            self.assertEqual(calls["n"], 1)

    def test_missing_capability_fails_and_blocks_descendant(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = IntentRuntime(tmp).run(sample(), {})
            self.assertEqual(result["status"], "INCOMPLETE")
            self.assertEqual(result["tasks"]["source"]["status"], "FAILED")
            self.assertEqual(result["tasks"]["package"]["status"], "BLOCKED")

    def test_cycle_is_rejected(self):
        bad = sample()
        bad["tasks"][0]["depends_on"] = ["package"]
        with self.assertRaises(IntentError):
            validate_intent(bad)

    def test_duplicate_ids_rejected(self):
        bad = sample()
        bad["tasks"][1]["id"] = "source"
        with self.assertRaises(IntentError):
            validate_intent(bad)


if __name__ == "__main__":
    unittest.main()
