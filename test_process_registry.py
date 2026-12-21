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


if __name__ == "__main__":
    unittest.main()
