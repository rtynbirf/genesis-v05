import json
import unittest
from pathlib import Path
from validate_target_production_cycle import validate

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / "AAPS/architecture/target_production_cycle.v0.1.0.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((ROOT / "AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json").read_text(encoding="utf-8"))

class TargetProductionCycleTests(unittest.TestCase):
    def test_baseline_valid(self):
        self.assertEqual(validate(DATA, REGISTRY), [])

    def test_preserves_all_71_source_stages(self):
        self.assertEqual([x["source_stage"] for x in DATA["stage_catalogue"]], list(range(1, 72)))

    def test_cannot_grant_execution_authority(self):
        changed = json.loads(json.dumps(DATA))
        changed["authority"]["execution_authority"] = True
        self.assertIn("execution_authority must remain false", validate(changed, REGISTRY))

    def test_preserves_all_cross_cutting_source_ids(self):
        changed = json.loads(json.dumps(DATA))
        changed["cross_cutting_processes"].pop()
        self.assertTrue(any("1561-1585" in e or "exactly 25" in e for e in validate(changed, REGISTRY)))

    def test_preserves_original_gate_ids(self):
        changed = json.loads(json.dumps(DATA))
        changed["gates"][0]["id"] = "G00"
        self.assertTrue(any("G01-G16" in e for e in validate(changed, REGISTRY)))

    def test_does_not_mint_cycle_ids(self):
        changed = json.loads(json.dumps(DATA))
        changed["existing_cycle_context"]["new_cycle_ids_created"] = ["F30"]
        self.assertIn("target blueprint must not mint new cycle IDs", validate(changed, REGISTRY))

    def test_gate_contracts_are_complete(self):
        self.assertEqual(len(DATA["gates"]), 16)
        self.assertTrue(all(g.get("acceptance_criteria") and g.get("failure_action") for g in DATA["gates"]))

    def test_genesis_crosswalk_preserves_all_eight_gates(self):
        self.assertEqual([g["id"] for g in DATA["genesis_gate_crosswalk"]], [f"G{i}" for i in range(8)])

    def test_failure_modes_are_explicit(self):
        self.assertGreaterEqual(len(DATA["failure_modes"]), 10)

    def test_uses_emergent_capability_graph_not_linear_spine(self):
        self.assertEqual(DATA["execution_semantics"]["model"], "EMERGENT_CAPABILITY_GRAPH")
        self.assertIn("not chronological phases", DATA["execution_semantics"]["domain_catalogue"])
        self.assertIn("not normative", DATA["execution_semantics"]["external_reference_policy"])

    def test_source_stage_two_is_mapped_to_research_domain(self):
        self.assertEqual(next(x["target_domain"] for x in DATA["stage_catalogue"] if x["source_stage"] == 2), "P01")

    def test_source_position_registry_is_complete_and_unassessed(self):
        ref = DATA["source_basis"]["position_registry"]
        self.assertEqual(ref["records"], 1585)
        self.assertEqual(ref["status"], "NORMALIZED_NOT_ASSESSED")
    def test_requires_source_review_dossier(self):
        changed = json.loads(json.dumps(DATA))
        changed["source_basis"]["review_dossier"]["id"] = "AAPS-MI-016"
        self.assertIn("source review dossier reference is missing or incorrect", validate(changed, REGISTRY))

if __name__ == "__main__":
    unittest.main()
