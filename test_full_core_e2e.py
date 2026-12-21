"""Full CORE e2e: charter → G01 → story → G02 → previs → G05 → master → G13 → QC → G14."""
from __future__ import annotations

import tempfile
import unittest

from process_registry import ProcessRegistry, default_core_path
from intent_runtime import IntentRuntime, builtin_handlers


class FullCoreE2ETests(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = ProcessRegistry.load(default_core_path())
        self.plan = [
            "DEV.charter",
            "DEV.story",
            "PRE.storyboard",
            "PRE.animatic",
            "POST.master",
            "QC.report",
        ]

    def test_full_core_chain_with_auto_gates_pass(self) -> None:
        skel = self.reg.intent_skeleton(
            self.plan,
            intent_id="full-core-e2e",
            auto_gates=True,
            gate_decision="APPROVED",
        )
        ids = [t["task_id"] for t in skel["tasks"]]
        for expected in (
            "DEV.charter",
            "GATE.G01",
            "DEV.story",
            "GATE.G02",
            "PRE.storyboard",
            "PRE.animatic",
            "GATE.G05",
            "POST.master",
            "GATE.G13",
            "QC.report",
            "GATE.G14",
        ):
            self.assertIn(expected, ids)

        g05 = next(t for t in skel["tasks"] if t["task_id"] == "GATE.G05")
        self.assertIn("PRE.storyboard", g05["depends_on"])
        self.assertIn("PRE.animatic", g05["depends_on"])

        with tempfile.TemporaryDirectory() as td:
            rt = IntentRuntime(
                builtin_handlers(),
                artifact_store=td,
                journal_path=f"{td}/j.jsonl",
            )
            run = rt.execute(rt.from_intent(skel), resume=False)
            self.assertEqual(run.verdict, "PASS")
            for gid in ("GATE.G01", "GATE.G02", "GATE.G05", "GATE.G13", "GATE.G14"):
                self.assertEqual(run.tasks[gid].status, "ACCEPTED")
                self.assertEqual(run.artifacts[gid].content["decision"], "APPROVED")
            self.assertEqual(run.artifacts["QC.report"].content["overall"], "PASS")
            self.assertEqual(skel["required_outputs"], ["GATE.G14"])


if __name__ == "__main__":
    unittest.main()
