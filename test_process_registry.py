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
        self.assertEqual(run.artifacts["DEV.charter"].content["kind"], "project_charter")
        self.assertEqual(run.artifacts["DEV.story"].content["kind"], "story_package")
        self.assertEqual(run.artifacts["PRE.storyboard"].content["kind"], "storyboard_package")
        self.assertEqual(run.artifacts["PRE.animatic"].content["kind"], "animatic_package")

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

    def test_gate_needs_revision_blocks_dependent(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "gate-rework",
            "objective": "G01 NEEDS_REVISION blocks next",
            "required_outputs": ["story"],
            "tasks": [
                {
                    "task_id": "g01",
                    "capability": "core.gate_decide",
                    "inputs": {
                        "gate_id": "G01",
                        "decision": "NEEDS_REVISION",
                        "notes": "missing audience",
                    },
                    "acceptance": {"type": "object", "required_keys": ["decision"]},
                },
                {
                    "task_id": "story",
                    "capability": "core.emit",
                    "depends_on": ["g01"],
                    "inputs": {"value": {"outline": "should not run"}},
                    "acceptance": {"type": "object"},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["g01"].status, "ACCEPTED")
        self.assertEqual(run.tasks["story"].status, "BLOCKED")
        self.assertEqual(run.verdict, "PARTIAL")
        self.assertTrue(
            any(
                e.get("reason") == "gate_not_approved"
                for e in run.events
                if e["kind"] == "TASK_BLOCKED"
            )
        )

    def test_core_charter_then_g01_approved(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "charter-g01",
            "objective": "real charter capability",
            "required_outputs": ["g01"],
            "tasks": [
                {
                    "task_id": "charter",
                    "capability": "core.charter",
                    "inputs": {
                        "title": "Why Series Pilot",
                        "objective": "explain natural phenomena",
                        "audience": "children 6-9",
                        "format": "2D episode 5min",
                        "constraints": ["no production assets until PAUSE lifted"],
                    },
                    "acceptance": {
                        "type": "object",
                        "required_keys": ["kind", "title", "audience"],
                    },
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
                    "acceptance": {"type": "object", "required_keys": ["kind", "decision"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["charter"].content["kind"], "project_charter")
        self.assertEqual(run.artifacts["g01"].content["decision"], "APPROVED")

    def test_core_story_requires_logline_and_beats(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "story-bad",
            "objective": "fail closed",
            "required_outputs": ["story"],
            "tasks": [
                {
                    "task_id": "story",
                    "capability": "core.story",
                    "inputs": {"logline": "only logline"},
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["story"].status, "FAILED")
        self.assertEqual(run.verdict, "PARTIAL")

    def test_core_story_then_g02_approved(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "story-g02",
            "objective": "charter → story → G02",
            "required_outputs": ["g02"],
            "tasks": [
                {
                    "task_id": "charter",
                    "capability": "core.charter",
                    "inputs": {
                        "title": "Pilot",
                        "objective": "curiosity",
                        "audience": "children 6-9",
                        "format": "2D 5min",
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind", "title"]},
                },
                {
                    "task_id": "story",
                    "capability": "core.story",
                    "depends_on": ["charter"],
                    "inputs": {
                        "logline": "A child asks why the sky is blue and finds a path of light.",
                        "theme": "observation",
                        "audience": "children 6-9",
                        "beats": [
                            {"id": "B01", "text": "Question appears"},
                            {"id": "B02", "text": "Experiment with light"},
                            {"id": "B03", "text": "Answer without spoiling wonder"},
                        ],
                    },
                    "acceptance": {
                        "type": "object",
                        "required_keys": ["kind", "logline", "beats"],
                    },
                },
                {
                    "task_id": "g02",
                    "capability": "core.gate_decide",
                    "depends_on": ["story"],
                    "inputs": {
                        "gate_id": "G02",
                        "decision": "APPROVED",
                        "evidence_map": {"story_package": "story"},
                        "required_evidence": ["story_package"],
                        "decided_by": "qa-agent",
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind", "decision"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        story = run.artifacts["story"].content
        self.assertEqual(story["kind"], "story_package")
        self.assertEqual(len(story["beats"]), 3)
        self.assertEqual(story["parent_charter_hash"], run.artifacts["charter"].content_hash)
        self.assertEqual(run.artifacts["g02"].content["decision"], "APPROVED")

    def test_core_storyboard_is_derived_from_story_beats(self):
        plan = ["DEV.charter", "DEV.story", "PRE.storyboard"]
        intent = self.reg.intent_skeleton(plan, intent_id="storyboard-smoke")
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        board = run.artifacts["PRE.storyboard"].content
        self.assertEqual(board["kind"], "storyboard_package")
        self.assertEqual(board["panel_count"], 3)
        self.assertEqual(board["panels"][0]["beat_id"], "B01")
        self.assertEqual(board["parent_story_hash"], run.artifacts["DEV.story"].content_hash)

    def test_core_animatic_builds_cumulative_timeline(self):
        plan = ["DEV.charter", "DEV.story", "PRE.storyboard", "PRE.animatic"]
        intent = self.reg.intent_skeleton(plan, intent_id="animatic-smoke")
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        animatic = run.artifacts["PRE.animatic"].content
        self.assertEqual(animatic["kind"], "animatic_package")
        self.assertEqual(animatic["frame_count"], 3)
        self.assertEqual(animatic["frames"][0]["start_s"], 0.0)
        self.assertEqual(animatic["duration_s"], 6.0)
        self.assertIsNone(animatic["media"])

    def test_storyboard_requires_panels_or_story(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "sb-bad",
            "objective": "fail closed",
            "required_outputs": ["sb"],
            "tasks": [
                {
                    "task_id": "sb",
                    "capability": "core.storyboard",
                    "inputs": {},
                    "acceptance": {"type": "object", "required_keys": ["kind"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["sb"].status, "FAILED")

    def test_storyboard_animatic_g05(self):
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "pre-g05",
            "objective": "story → board → animatic → G05",
            "required_outputs": ["g05"],
            "tasks": [
                {
                    "task_id": "story",
                    "capability": "core.story",
                    "inputs": {
                        "logline": "Light scatters in air.",
                        "beats": ["Question", "Scatter", "Sky blue"],
                    },
                    "acceptance": {"type": "object", "required_keys": ["kind", "beats"]},
                },
                {
                    "task_id": "board",
                    "capability": "core.storyboard",
                    "depends_on": ["story"],
                    "inputs": {},
                    "acceptance": {"type": "object", "required_keys": ["kind", "panels"]},
                },
                {
                    "task_id": "anim",
                    "capability": "core.animatic",
                    "depends_on": ["board"],
                    "inputs": {"seconds_per_panel": 1.5},
                    "acceptance": {"type": "object", "required_keys": ["kind", "duration_s"]},
                },
                {
                    "task_id": "g05",
                    "capability": "core.gate_decide",
                    "depends_on": ["anim"],
                    "inputs": {
                        "gate_id": "G05",
                        "decision": "APPROVED",
                        "evidence_map": {"animatic_package": "anim"},
                        "required_evidence": ["animatic_package"],
                        "decided_by": "qa-agent",
                    },
                    "acceptance": {"type": "object", "required_keys": ["decision"]},
                },
            ],
        }
        runtime = IntentRuntime(builtin_handlers())
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["board"].content["panel_count"], 3)
        self.assertEqual(run.artifacts["anim"].content["duration_s"], 4.5)
        self.assertIsNone(run.artifacts["anim"].content["media"])
        self.assertEqual(run.artifacts["g05"].content["decision"], "APPROVED")


if __name__ == "__main__":
    unittest.main()
