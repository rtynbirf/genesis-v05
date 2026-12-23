import unittest

from item_068_concept_package import (
    V1_DURATION_RANGE,
    V1_RESOLUTION,
    SOURCE_TITLE,
    assemble_concept_package,
)
from test_item_067 import inputs as selection_inputs


def inputs(packager="Integration Engineer"):
    data = selection_inputs()
    from item_067_concept_selection import select_concept
    selection = select_concept(json.loads(json.dumps(data)))
    return {
        "selection_record": selection,
        "selection_sha256": selection["selection_sha256"],
        "gate_results": data["gate_results"],
        "packaged_by": packager,
        "packaged_on": "2026-12-22",
        "acceptance_contract": {
            "duration_range_seconds": [60.0, 120.0],
            "resolution": "3840x2160",
            "rights_clean": True,
            "max_retry_budget_per_shot": 3,
        },
    }


import json  # noqa: E402


class ConceptPackage068Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE, "Формирование Concept Package.")

    def test_valid_package_assembled(self):
        result = assemble_concept_package(inputs())
        self.assertEqual(result["package_status"], "ASSEMBLED_PENDING_APPROVAL")
        self.assertEqual(result["approval_status"], "NOT_APPROVED")

    def test_concept_id_deterministic(self):
        result = assemble_concept_package(inputs())
        self.assertEqual(result["concept_id"], "P-61-CONCEPT-V1")

    def test_frozen_before_production(self):
        contract = assemble_concept_package(inputs())["frozen_acceptance_contract"]
        self.assertTrue(contract["frozen_before_production"])
        self.assertEqual(contract["contract_id"], "ACCEPTANCE_CONTRACT_V1")

    def test_l0_l3_gates_present(self):
        gates = assemble_concept_package(inputs())["frozen_acceptance_contract"]["gates"]
        self.assertEqual(set(gates),
                         {"L0_technical", "L1_structural", "L2_artistic", "L3_audience"})

    def test_judge_ensemble_pareto_semantics(self):
        ensemble = assemble_concept_package(inputs())["frozen_acceptance_contract"]["judge_ensemble"]
        self.assertEqual(ensemble["min_distinct_model_families"], 3)
        self.assertTrue(ensemble["self_preference_bias_elimination"])

    def test_v1_hard_constraints(self):
        constraints = assemble_concept_package(inputs())["frozen_acceptance_contract"]["hard_constraints"]
        self.assertEqual(constraints["duration_range_seconds"], V1_DURATION_RANGE)
        self.assertEqual(constraints["resolution"], V1_RESOLUTION)
        self.assertTrue(constraints["rights_clean"])

    def test_lineage_chain(self):
        lineage = assemble_concept_package(inputs())["lineage"]
        self.assertIn("GEN-PROD-059_synopsis_sha256", lineage)
        self.assertIn("GEN-PROD-060_variants_sha256", lineage)
        self.assertIn("GEN-PROD-061_comparison_sha256", lineage)
        self.assertIn("GEN-PROD-067_selection_sha256", lineage)
        self.assertEqual(set(lineage["gates"]),
                         {"GEN-PROD-062", "GEN-PROD-063", "GEN-PROD-064",
                          "GEN-PROD-065", "GEN-PROD-066"})

    def test_deterministic_hash(self):
        self.assertEqual(assemble_concept_package(inputs())["concept_package_sha256"],
                         assemble_concept_package(inputs())["concept_package_sha256"])

    def test_selection_binding_enforced(self):
        data = inputs()
        data["selection_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_approved_selection_rejected(self):
        data = inputs()
        data["selection_record"]["approval_status"] = "APPROVED"
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_missing_gate_rejected(self):
        data = inputs()
        del data["gate_results"]["GEN-PROD-065"]
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_gate_from_other_package_rejected(self):
        data = inputs()
        data["gate_results"]["GEN-PROD-063"]["upstream_variants_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_failed_conditional_gate_blocks(self):
        data = selection_inputs(series_planned=True)
        from test_item_066 import inputs as series_inputs
        from test_item_067 import run as run_module
        bad = series_inputs(verdicts={"V1": "PASS", "V2": "FAIL", "V3": "PASS"})
        bad["variants_package"] = data["variants_package"]
        bad["variants_package_sha256"] = data["variants_package_sha256"]
        data["gate_results"]["GEN-PROD-066"] = run_module(
            bad, "item_066_series_potential", "check_series_potential")
        selection = {
            "item_id": "GEN-PROD-067",
            "selection_status": "SELECTED_PENDING_APPROVAL",
            "approval_status": "NOT_APPROVED",
            "upstream_synopsis_sha256": data["variants_package"]["upstream_synopsis_sha256"],
            "upstream_variants_sha256": data["variants_package_sha256"],
            "comparison_sha256": data["comparison_sha256"],
            "selected_variant_id": "V1",
            "selected_variant": data["variants_package"]["variants"][0],
            "selection_sha256": "fake",
            "project_id": "P-61",
        }
        with self.assertRaises(ValueError):
            assemble_concept_package({
                "selection_record": selection,
                "selection_sha256": "fake",
                "gate_results": data["gate_results"],
                "packaged_by": "X",
                "packaged_on": "2026-12-22",
                "acceptance_contract": {
                    "duration_range_seconds": [60.0, 120.0],
                    "resolution": "3840x2160",
                    "rights_clean": True,
                    "max_retry_budget_per_shot": 3,
                },
            })

    def test_relaxed_duration_rejected(self):
        data = inputs()
        data["acceptance_contract"]["duration_range_seconds"] = [30.0, 200.0]
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_relaxed_resolution_rejected(self):
        data = inputs()
        data["acceptance_contract"]["resolution"] = "1920x1080"
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_rights_not_clean_rejected(self):
        data = inputs()
        data["acceptance_contract"]["rights_clean"] = False
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_retry_budget_bounds(self):
        data = inputs()
        data["acceptance_contract"]["max_retry_budget_per_shot"] = 5
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_invalid_packaged_on_rejected(self):
        data = inputs()
        data["packaged_on"] = "not-a-date"
        with self.assertRaises(ValueError):
            assemble_concept_package(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["extra"] = 1
        with self.assertRaises(ValueError):
            assemble_concept_package(data)


if __name__ == "__main__":
    unittest.main()
