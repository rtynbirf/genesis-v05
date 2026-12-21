import unittest

from nar_022_narrative_event_graph import compile_narrative_event_graph


def inputs():
    return {
        "project_id": "P-61",
        "concept_ref": {
            "concept_id": "P-61-CONCEPT-V1",
            "concept_package_ref": "70175e478f75f3e6" + "0" * 48,
        },
        "version": "1.0",
        "compiled_by": "Narrative Editor",
        "compiled_on": "2026-12-22",
        "entities": [
            {"entity_id": "ANT", "entity_type": "character", "name": "Муравей"},
            {"entity_id": "PEBBLE", "entity_type": "object", "name": "Камешек"},
            {"entity_id": "MEADOW", "entity_type": "place", "name": "Поляна"},
        ],
        "events": [
            {
                "event_id": "E1",
                "event_type": "event",
                "description": "Муравей находит первый камешек",
                "precondition_states": ["MEADOW:утро"],
                "action": "ANT замечает PEBBLE",
                "postcondition_states": ["PEBBLE:замечен"],
                "participants": ["ANT", "PEBBLE"],
                "evidence_refs": ["BEAT-001"],
            },
            {
                "event_id": "E2",
                "event_type": "action",
                "description": "Муравей несёт камешек к гнезду",
                "precondition_states": ["PEBBLE:замечен"],
                "action": "ANT поднимает и переносит PEBBLE",
                "postcondition_states": ["PEBBLE:у гнезда"],
                "participants": ["ANT", "PEBBLE"],
                "evidence_refs": ["BEAT-002"],
            },
            {
                "event_id": "E3",
                "event_type": "consequence",
                "description": "Второй камешек выстраивается в парность",
                "precondition_states": ["PEBBLE:у гнезда"],
                "action": "PEBBLE-2 занимает парную позицию",
                "postcondition_states": ["PATTERN:парность видна"],
                "participants": ["PEBBLE"],
                "evidence_refs": ["BEAT-003"],
            },
        ],
        "links": [
            {"link_id": "L1", "source": "E1", "target": "E2", "relation": "causes",
             "evidence_refs": ["CAUSAL-01"]},
            {"link_id": "L2", "source": "E2", "target": "E3", "relation": "causes",
             "evidence_refs": ["CAUSAL-02"]},
        ],
        "human_review": {"status": "not_reviewed"},
    }


class NarrativeEventGraphNAR022Tests(unittest.TestCase):
    def test_compile_valid(self):
        result = compile_narrative_event_graph(inputs())
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(result["counts"], {"entities": 3, "events": 3, "links": 2})
        self.assertFalse(result["errors"])

    def test_approved_status(self):
        data = inputs()
        data["human_review"] = {"status": "approved", "reviewer_id": "PRODUCER",
                                "decision_ref": "DEC-NAR-1"}
        self.assertEqual(compile_narrative_event_graph(data)["status"], "IMPLEMENTED")

    def test_approved_requires_reviewer(self):
        data = inputs()
        data["human_review"] = {"status": "approved"}
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_causal_link_requires_evidence(self):
        data = inputs()
        data["links"][0]["evidence_refs"] = []
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_non_causal_link_without_evidence_allowed(self):
        data = inputs()
        data["links"].append({"link_id": "L3", "source": "E1", "target": "E3",
                              "relation": "motivates", "evidence_refs": []})
        result = compile_narrative_event_graph(data)
        self.assertFalse(result["errors"])

    def test_unknown_link_endpoint(self):
        data = inputs()
        data["links"][0]["target"] = "E9"
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_unknown_participant(self):
        data = inputs()
        data["events"][0]["participants"].append("WASP")
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_causal_cycle_rejected(self):
        data = inputs()
        data["links"].append({"link_id": "LC", "source": "E3", "target": "E1",
                              "relation": "causes", "evidence_refs": ["C3"]})
        result = compile_narrative_event_graph(data)
        self.assertTrue(any("cycle" in e for e in result["errors"]))
        self.assertEqual(result["status"], "VALIDATION_ERRORS")

    def test_precedes_cycle_rejected(self):
        data = inputs()
        data["links"].append({"link_id": "LP1", "source": "E2", "target": "E1",
                              "relation": "precedes", "evidence_refs": []})
        result = compile_narrative_event_graph(data)
        self.assertTrue(any("cycle" in e for e in result["errors"]))

    def test_state_change_requires_postconditions(self):
        data = inputs()
        data["events"][1]["event_type"] = "state_change"
        data["events"][1]["postcondition_states"] = []
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_duplicate_entity_rejected(self):
        data = inputs()
        data["entities"][1]["entity_id"] = "ANT"
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_duplicate_event_rejected(self):
        data = inputs()
        data["events"][1]["event_id"] = "E1"
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_duplicate_link_rejected(self):
        data = inputs()
        data["links"][1]["link_id"] = "L1"
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_contradicts_self_rejected(self):
        data = inputs()
        data["links"].append({"link_id": "LX", "source": "E1", "target": "E1",
                              "relation": "contradicts", "evidence_refs": []})
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_orphan_event_warns(self):
        data = inputs()
        data["events"].append({
            "event_id": "E4", "event_type": "dramatic_beat",
            "description": "Изолированный такт",
            "precondition_states": [], "action": "взгляд", "postcondition_states": [],
            "participants": ["ANT"], "evidence_refs": ["BEAT-009"],
        })
        result = compile_narrative_event_graph(data)
        self.assertTrue(any("E4" in w for w in result["warnings"]))

    def test_invalid_date_rejected(self):
        data = inputs()
        data["compiled_on"] = "2026-00-01"
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_concept_ref_required(self):
        data = inputs()
        del data["concept_ref"]["concept_package_ref"]
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_deterministic_hash(self):
        self.assertEqual(compile_narrative_event_graph(inputs())["nar_ledger_sha256"],
                         compile_narrative_event_graph(inputs())["nar_ledger_sha256"])

    def test_unknown_input_field(self):
        data = inputs()
        data["extra"] = 1
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)


class NarrativeStateContinuityTests(unittest.TestCase):
    """GOAP state-space continuity (Orkin 2005) — wave 2, world-practice integration."""

    def test_uncovered_precondition_reported_as_gap(self):
        data = inputs()
        data["events"][1]["precondition_states"] = ["PEBBLE:не найден"]
        result = compile_narrative_event_graph(data)
        self.assertTrue(any("state continuity gaps" in w and "E2" in w
                            for w in result["warnings"]))

    def test_initial_states_cover_entry_preconditions(self):
        data = inputs()
        data["initial_states"] = ["MEADOW:утро"]
        result = compile_narrative_event_graph(data)
        self.assertFalse(any("state continuity gaps" in w for w in result["warnings"]))
        self.assertEqual(result["initial_states"], ["MEADOW:утро"])

    def test_without_initial_states_entry_precondition_is_flagged(self):
        result = compile_narrative_event_graph(inputs())
        self.assertTrue(any("state continuity gaps" in w and "E1" in w
                            for w in result["warnings"]))

    def test_invalid_initial_states_rejected(self):
        data = inputs()
        data["initial_states"] = [""]
        with self.assertRaises(ValueError):
            compile_narrative_event_graph(data)

    def test_continuity_gap_does_not_break_compilation(self):
        result = compile_narrative_event_graph(inputs())
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["status"], "HUMAN_APPROVAL_REQUIRED")


if __name__ == "__main__":
    unittest.main()
