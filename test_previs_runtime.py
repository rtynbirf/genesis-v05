import unittest

from intent_runtime import IntentRuntime, builtin_handlers


def _intent(extra=None):
    tasks = [
        {"task_id": "story", "capability": "core.story", "inputs": {"logline": "l", "beats": ["a", "b"]}},
        {"task_id": "board", "capability": "core.storyboard", "depends_on": ["story"]},
        {"task_id": "anim", "capability": "core.animatic", "depends_on": ["board"], "inputs": {"seconds_per_panel": 1.5}},
        {
            "task_id": "qc",
            "capability": "core.previs_qc",
            "depends_on": ["board", "anim"],
            "acceptance": {"type": "object", "required_keys": ["passed"]},
        },
    ]
    return {"intent_id": "previs-e2e", "objective": "story to QC", "required_outputs": ["qc"], "tasks": tasks}


class PrevisRuntimeE2E(unittest.TestCase):
    def test_registered(self):
        self.assertIn("core.previs_qc", builtin_handlers())

    def test_story_to_previs_qc_passes(self):
        rt = IntentRuntime(builtin_handlers())
        run = rt.execute(rt.from_intent(_intent()))
        self.assertEqual(run.verdict, "PASS")
        report = run.artifacts["qc"].content
        self.assertTrue(report["passed"])
        self.assertEqual(report["checked"], ["storyboard", "animatic"])

    def test_bad_animatic_fails_closed(self):
        payload = _intent()
        payload["tasks"][2]["inputs"] = {"frames": [{"id": "F1", "panel_id": "NOPE", "duration_s": 1.0}]}
        rt = IntentRuntime(builtin_handlers())
        run = rt.execute(rt.from_intent(payload))
        self.assertEqual(run.tasks["qc"].status, "FAILED")
        self.assertEqual(run.verdict, "PARTIAL")


if __name__ == "__main__":
    unittest.main()
