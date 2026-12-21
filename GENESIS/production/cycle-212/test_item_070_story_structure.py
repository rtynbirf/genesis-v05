import unittest

from item_070_story_structure import (
    compile_story_structure,
    DEFAULT_PHASE_ORDER,
    REQUIRED_PHASES,
)


def sample():
    phases = {
        phase: {
            "summary": phase,
            "dramatic_function": "move story",
            "entry_state": "state A",
            "exit_state": "state B",
            "evidence_refs": ["SYNTH-" + phase],
        }
        for phase in REQUIRED_PHASES
    }
    beats = [
        {
            "beat_id": phase,
            "phase": phase,
            "order": index + 1,
            "title": phase,
            "description": "Synthetic placeholder",
            "dramatic_function": "advance",
            "owner_id": "WRITER",
            "duration_seconds": 10,
            "character_ids": [],
            "evidence_refs": ["SYNTH-" + phase],
        }
        for index, phase in enumerate(REQUIRED_PHASES)
    ]
    return {
        "project_id": "DEMO",
        "concept_id": "C1",
        "concept_package_ref": "PKG1",
        "version": "1.0",
        "prepared_by": "WRITER",
        "prepared_on": "2026-12-20",
        "target_duration_seconds": 60,
        "phases": phases,
        "beats": beats,
        "human_review": {"status": "not_reviewed"},
        "source_refs": ["SYNTHETIC"],
    }


def custom_sample():
    phase_order = ["discovery", "complication", "reframing"]
    phases = {
        phase: {
            "summary": phase,
            "dramatic_function": "serve the specific story form",
            "entry_state": "prior state",
            "exit_state": "new state",
            "evidence_refs": ["SYNTH-" + phase],
        }
        for phase in phase_order
    }
    beats = [
        {
            "beat_id": "B-" + phase,
            "phase": phase,
            "order": index + 1,
            "title": phase,
            "description": "A story-specific beat",
            "dramatic_function": "reveal or deepen",
            "owner_id": "WRITER",
            "duration_seconds": 10,
            "character_ids": [],
            "evidence_refs": ["SYNTH-" + phase],
        }
        for index, phase in enumerate(phase_order)
    ]
    return {
        "project_id": "DEMO",
        "concept_id": "C2",
        "concept_package_ref": "PKG2",
        "version": "2.0",
        "prepared_by": "WRITER",
        "prepared_on": "2026-12-21",
        "target_duration_seconds": 60,
        "structure_profile": "discovery-driven circular narrative",
        "structure_rationale": "The story's emotional effect depends on gradual reinterpretation and return.",
        "phase_order": phase_order,
        "phases": phases,
        "beats": beats,
        "human_review": {"status": "not_reviewed"},
        "source_refs": ["SYNTHETIC"],
    }


class StoryStructure070Tests(unittest.TestCase):
    def test_valid_legacy_profile_requires_human_approval(self):
        result = compile_story_structure(sample())
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["structure"]["phase_order"], list(DEFAULT_PHASE_ORDER))
        self.assertEqual(result["structure"]["structure_profile"], "legacy_four_phase")

    def test_approved(self):
        payload = sample()
        payload["human_review"] = {
            "status": "approved",
            "reviewer_id": "PRODUCER",
            "decision_ref": "DEC-70",
            "reviewed_at": "2026-12-20",
        }
        self.assertEqual(compile_story_structure(payload)["status"], "IMPLEMENTED")

    def test_custom_three_phase_form(self):
        result = compile_story_structure(custom_sample())
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["structure"]["phase_order"], ["discovery", "complication", "reframing"])

    def test_custom_five_phase_form(self):
        payload = custom_sample()
        extra = {
            "summary": "aftermath",
            "dramatic_function": "leave a deliberate afterimage",
            "entry_state": "choice made",
            "exit_state": "new equilibrium",
            "evidence_refs": ["SYNTH-aftermath"],
        }
        payload["phases"]["aftermath"] = extra
        payload["phase_order"].append("aftermath")
        payload["beats"].append({
            "beat_id": "B-aftermath",
            "phase": "aftermath",
            "order": 4,
            "title": "aftermath",
            "description": "The consequence remains visible",
            "dramatic_function": "resonance",
            "owner_id": "WRITER",
            "duration_seconds": 5,
            "character_ids": [],
            "evidence_refs": ["SYNTH-aftermath"],
        })
        result = compile_story_structure(payload)
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")

    def test_custom_structure_requires_explicit_order(self):
        payload = custom_sample()
        payload.pop("phase_order")
        result = compile_story_structure(payload)
        self.assertIn("phase_order must be a non-empty ordered list of phase IDs", result["errors"])

    def test_custom_structure_requires_rationale(self):
        payload = custom_sample()
        payload["structure_rationale"] = ""
        result = compile_story_structure(payload)
        self.assertTrue(any("structure_rationale" in error for error in result["errors"]))

    def test_duplicate_phase_order(self):
        payload = custom_sample()
        payload["phase_order"] = ["discovery", "discovery", "reframing"]
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_missing_phase(self):
        payload = sample()
        del payload["phases"]["climax"]
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_beat_each_phase(self):
        payload = sample()
        payload["beats"].pop()
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_unknown_phase_reference(self):
        payload = sample()
        payload["beats"][0]["phase"] = "epilogue"
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_unhashable_phase_reference_is_rejected(self):
        payload = sample()
        payload["beats"][0]["phase"] = ["not", "a", "phase-id"]
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_duplicate_beat_id(self):
        payload = sample()
        payload["beats"][1]["beat_id"] = payload["beats"][0]["beat_id"]
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_order_strict(self):
        payload = sample()
        payload["beats"][1]["order"] = 1
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_duration_overrun(self):
        payload = sample()
        payload["beats"][0]["duration_seconds"] = 100
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_duration_underallocation_warns(self):
        self.assertTrue(compile_story_structure(sample())["warnings"])

    def test_negative_duration(self):
        payload = sample()
        payload["beats"][0]["duration_seconds"] = -1
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_missing_evidence(self):
        payload = sample()
        payload["beats"][0]["evidence_refs"] = []
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_missing_phase_evidence(self):
        payload = sample()
        payload["phases"]["beginning"]["evidence_refs"] = []
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_review_approval_requires_ref(self):
        payload = sample()
        payload["human_review"] = {
            "status": "approved",
            "reviewer_id": "P",
            "reviewed_at": "now",
        }
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_revision_warning(self):
        payload = sample()
        payload["human_review"] = {"status": "revise"}
        self.assertTrue(compile_story_structure(payload)["warnings"])

    def test_wrong_duration_type(self):
        payload = sample()
        payload["target_duration_seconds"] = 1.5
        self.assertTrue(compile_story_structure(payload)["errors"])

    def test_nonlinear_story_time_is_distinct_from_audience_order(self):
        payload = custom_sample()
        payload["beats"][0]["story_time_order"] = 3
        payload["beats"][1]["story_time_order"] = 1
        payload["beats"][2]["story_time_order"] = 2
        result = compile_story_structure(payload)
        self.assertFalse(result["errors"])
        self.assertEqual(result["structure"]["beats"][0]["story_time_order"], 3)
        self.assertEqual(result["structure"]["beats"][0]["order"], 1)

    def test_causal_parent_reference_must_resolve(self):
        payload = custom_sample()
        payload["beats"][1]["causal_parent_beat_ids"] = ["UNKNOWN"]
        result = compile_story_structure(payload)
        self.assertTrue(any("unknown causal parent" in error for error in result["errors"]))

    def test_causal_parent_reference_is_not_inferred(self):
        payload = custom_sample()
        payload["beats"][1]["causal_parent_beat_ids"] = ["B-discovery"]
        result = compile_story_structure(payload)
        self.assertFalse(result["errors"])

    def test_hash_deterministic(self):
        self.assertEqual(
            compile_story_structure(sample())["output_sha256"],
            compile_story_structure(sample())["output_sha256"],
        )

    def test_hash_changes(self):
        payload = sample()
        before = compile_story_structure(payload)["output_sha256"]
        payload["version"] = "2"
        self.assertNotEqual(before, compile_story_structure(payload)["output_sha256"])

    def test_input_not_mutated(self):
        payload = sample()
        before = repr(payload)
        compile_story_structure(payload)
        self.assertEqual(repr(payload), before)

    def test_non_object(self):
        self.assertTrue(compile_story_structure(None)["errors"])

    def test_beat_limit(self):
        payload = sample()
        payload["beats"] *= 31
        self.assertTrue(compile_story_structure(payload)["errors"])


if __name__ == "__main__":
    unittest.main()
