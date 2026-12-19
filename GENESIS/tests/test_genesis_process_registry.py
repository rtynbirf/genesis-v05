import copy
import unittest
from GENESIS.tools.validate_genesis_process_registry import validate

CYCLES = ["C12", "C13", "C14", "C16", "C17", "I74", "I75", "F28"]

def valid_data():
    names = ["emerge", "differentiate", "interact", "transform", "repeat",
             "detect_pattern", "order", "verify", "generalize", "transmit",
             "restructure", "generate_new"]
    return {
        "schema_version": "1.0.0",
        "kind": "genesis_emergence_process_registry",
        "production_enabled": False,
        "semantics": {
            "verbs_are": "non-linear capabilities and narrative operations, not mandatory chronological stages.",
            "event_causality": "append-only and acyclic"
        },
        "verbs": [{"id": f"G{i:02d}", "verb": name} for i, name in enumerate(names, 1)],
        "cycle_bindings": [{"cycle_id": cid, "verbs": ["emerge", "verify"]} for cid in CYCLES],
        "doctrine_path": "GENESIS/architecture/GENESIS-EMERGENCE-PROCESS-DOCTRINE.v1.0.md",
        "scenario_grammar_path": "GENESIS/scenarios/GENESIS-EMERGENCE-SCENARIO-GRAMMAR.v1.0.md"
    }

class EmergenceRegistryTests(unittest.TestCase):
    def test_valid_registry_passes(self):
        self.assertEqual(validate(valid_data(), CYCLES), [])

    def test_duplicate_verb_rejected(self):
        data = valid_data()
        data["verbs"][1]["verb"] = data["verbs"][0]["verb"]
        self.assertTrue(validate(data, CYCLES))

    def test_missing_verb_rejected(self):
        data = valid_data()
        data["verbs"].pop()
        self.assertTrue(validate(data, CYCLES))

    def test_unknown_cycle_rejected(self):
        data = valid_data()
        data["cycle_bindings"][0]["cycle_id"] = "F99"
        self.assertTrue(validate(data, CYCLES))

    def test_missing_cycle_binding_rejected(self):
        data = valid_data()
        data["cycle_bindings"].pop()
        self.assertTrue(validate(data, CYCLES))

    def test_forced_linear_pipeline_rejected(self):
        data = valid_data()
        data["semantics"]["verbs_are"] = "mandatory chronological stages"
        self.assertTrue(validate(data, CYCLES))

    def test_premature_production_enable_rejected(self):
        data = valid_data()
        data["production_enabled"] = True
        self.assertTrue(validate(data, CYCLES))

if __name__ == "__main__":
    unittest.main()
