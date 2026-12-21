import unittest

from intent_runtime import IntentRuntime, builtin_handlers
from process_registry import ProcessRegistry, default_core_path


class QcCapabilityTests(unittest.TestCase):
    def test_master_and_qc_report_on_previs(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "qc-chain",
            "objective": "story→board→anim→master→qc",
            "required_outputs": ["qc"],
            "tasks": [
                {
                    "task_id": "story",
                    "capability": "core.story",
                    "inputs": {
                        "logline": "Sky is blue.",
                        "beats": ["Q", "Scatter", "Answer"],
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
                {
                    "task_id": "board",
                    "capability": "core.storyboard",
                    "depends_on": ["story"],
                    "inputs": {},
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
                {
                    "task_id": "anim",
                    "capability": "core.animatic",
                    "depends_on": ["board"],
                    "inputs": {"seconds_per_panel": 2.0},
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
                {
                    "task_id": "master",
                    "capability": "core.master",
                    "depends_on": ["story", "board", "anim"],
                    "inputs": {"title": "Pilot master"},
                    "acceptance": {"type": "object", "required_keys": ["kind", "upstream"]},
                },
                {
                    "task_id": "qc",
                    "capability": "core.qc_report",
                    "depends_on": ["story", "board", "anim", "master"],
                    "inputs": {},
                    "acceptance": {"type": "object", "required_keys": ["overall", "results"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["qc"].content["overall"], "PASS")
        self.assertGreaterEqual(run.artifacts["qc"].content["check_count"], 4)
        self.assertEqual(run.artifacts["qc"].content["fail_count"], 0)
        self.assertIsNone(run.artifacts["master"].content["media"])

    def test_qc_report_fails_when_animatic_has_media(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "qc-media-fail",
            "objective": "media under PAUSE must fail QC",
            "required_outputs": ["qc"],
            "tasks": [
                {
                    "task_id": "anim",
                    "capability": "core.emit",
                    "inputs": {
                        "value": {
                            "kind": "animatic_package",
                            "frames": [{"id": "F01", "duration_s": 1}],
                            "frame_count": 1,
                            "duration_s": 1.0,
                            "media": {"path": "forbidden.mp4"},
                        }
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
                {
                    "task_id": "qc",
                    "capability": "core.qc_report",
                    "depends_on": ["anim"],
                    "inputs": {},
                    "acceptance": {"type": "object", "required_keys": ["overall"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["qc"].status, "ACCEPTED")
        self.assertEqual(run.artifacts["qc"].content["overall"], "FAIL")
        self.assertGreaterEqual(run.artifacts["qc"].content["fail_count"], 1)

    def test_full_core_skeleton_executes(self):
        reg = ProcessRegistry.load(default_core_path())
        plan = [
            "DEV.charter",
            "DEV.story",
            "PRE.storyboard",
            "PRE.animatic",
            "POST.master",
            "QC.report",
        ]
        intent = reg.intent_skeleton(plan, intent_id="full-core")
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["POST.master"].content["kind"], "master_package")
        self.assertEqual(run.artifacts["QC.report"].content["kind"], "qc_report")
        self.assertEqual(run.artifacts["QC.report"].content["overall"], "PASS")


if __name__ == "__main__":
    unittest.main()
