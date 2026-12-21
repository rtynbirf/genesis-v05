import unittest

from item_067_concept_selection import SOURCE_TITLE, select_concept
from test_item_061 import package
from test_item_062 import inputs as audience_inputs
from test_item_063 import inputs as dramatic_inputs
from test_item_064 import inputs as visual_inputs
from test_item_065 import inputs as animatic_inputs
from test_item_066 import inputs as series_inputs


def full_chain(series_planned=True):
    pkg = package()
    pkg_sha = pkg["variants_sha256"]

    from item_061_concept_comparison import compare_concepts
    comparison = compare_concepts({
        "variants_package": pkg,
        "variants_package_sha256": pkg_sha,
        "assessments": [
            {"variant_id": "V1", "dimensions": {"originality": 3, "expressiveness": 4,
                                                "feasibility": 3, "potential": 4},
             "rationale": "balanced", "evidence_refs": ["E-V1"], "assessed_by": "Panel Lead"},
            {"variant_id": "V2", "dimensions": {"originality": 4, "expressiveness": 4,
                                                "feasibility": 2, "potential": 4},
             "rationale": "riskier", "evidence_refs": ["E-V2"], "assessed_by": "Panel Lead"},
            {"variant_id": "V3", "dimensions": {"originality": 2, "expressiveness": 2,
                                                "feasibility": 3, "potential": 3},
             "rationale": "weaker", "evidence_refs": ["E-V3"], "assessed_by": "Panel Lead"},
        ],
        "assessor": "Panel Lead",
        "independent_reviewer": "Editor B",
    })

    gates = {}
    for item, builder in ((62, audience_inputs), (63, dramatic_inputs),
                          (64, visual_inputs), (65, animatic_inputs)):
        gate = builder()
        gate["variants_package"] = pkg
        gate["variants_package_sha256"] = pkg_sha
        gates[f"GEN-PROD-{item:03d}"] = builder_module(item, gate)
    gate66 = series_inputs(series_planned=series_planned)
    gate66["variants_package"] = pkg
    gate66["variants_package_sha256"] = pkg_sha
    gates["GEN-PROD-066"] = run(gate66, "item_066_series_potential", "check_series_potential")

    return pkg, pkg_sha, comparison, gates


def builder_module(item, gate_data):
    module = {
        62: ("item_062_audience_fit", "check_audience_fit"),
        63: ("item_063_dramatic_potential", "check_dramatic_potential"),
        64: ("item_064_visual_potential", "check_visual_potential"),
        65: ("item_065_animatic_expressiveness", "check_animatic_expressiveness"),
    }[item]
    return run(gate_data, *module)


def run(data, module_name, entry):
    import importlib
    mod = importlib.import_module(module_name)
    return getattr(mod, entry)(data)


def inputs(series_planned=True, selected="V1", decider="Studio Head"):
    pkg, pkg_sha, comparison, gates = full_chain(series_planned)
    return {
        "variants_package": pkg,
        "variants_package_sha256": pkg_sha,
        "comparison_result": comparison,
        "comparison_sha256": comparison["comparison_sha256"],
        "gate_results": gates,
        "selected_variant_id": selected,
        "decision_rationale": "V1 balances originality and feasibility for the pilot",
        "decided_by": decider,
        "authority_role": "Studio Head",
        "decided_on": "2026-12-22",
    }


class ConceptSelection067Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE, "Выбор основной концепции.")

    def test_valid_selection_recorded(self):
        result = select_concept(inputs())
        self.assertEqual(result["selection_status"], "SELECTED_PENDING_APPROVAL")
        self.assertEqual(result["approval_status"], "NOT_APPROVED")
        self.assertEqual(result["selected_variant"]["variant_id"], "V1")

    def test_dominated_variant_can_never_be_selected(self):
        with self.assertRaises(ValueError):
            select_concept(inputs(selected="V3"))

    def test_front_candidates_preserved(self):
        result = select_concept(inputs())
        self.assertEqual(result["pareto_front"], ["V1", "V2"])
        self.assertEqual(result["not_selected_front_candidates"], ["V2"])

    def test_deterministic_hash(self):
        self.assertEqual(select_concept(inputs())["selection_sha256"],
                         select_concept(inputs())["selection_sha256"])

    def test_gate_binding_recorded(self):
        result = select_concept(inputs())
        self.assertEqual(set(result["gate_binding"]),
                         {"GEN-PROD-062", "GEN-PROD-063", "GEN-PROD-064",
                          "GEN-PROD-065", "GEN-PROD-066"})
        self.assertEqual(result["gate_binding"]["GEN-PROD-066"]["disposition"], "PASSED")

    def test_waived_series_gate_accepted_with_reason(self):
        result = select_concept(inputs(series_planned=False))
        self.assertEqual(result["gate_binding"]["GEN-PROD-066"]["disposition"], "WAIVED")
        self.assertIn("waiver_reason", result["gate_binding"]["GEN-PROD-066"])

    def test_failed_series_gate_blocks_selection(self):
        data = inputs(series_planned=True)
        failed = dict(data["gate_results"]["GEN-PROD-066"])
        # rebuild the 066 gate with a FAIL verdict for V2
        from test_item_066 import inputs as series_inputs
        bad = series_inputs(verdicts={"V1": "PASS", "V2": "FAIL", "V3": "PASS"})
        bad["variants_package"] = data["variants_package"]
        bad["variants_package_sha256"] = data["variants_package_sha256"]
        failed = run(bad, "item_066_series_potential", "check_series_potential")
        data["gate_results"]["GEN-PROD-066"] = failed
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_missing_mandatory_gate_rejected(self):
        data = inputs()
        del data["gate_results"]["GEN-PROD-063"]
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_wrong_gate_item_rejected(self):
        data = inputs()
        data["gate_results"]["GEN-PROD-064"]["item_id"] = "GEN-PROD-999"
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_gate_from_other_package_rejected(self):
        data = inputs()
        data["gate_results"]["GEN-PROD-062"]["upstream_variants_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_comparison_binding_enforced(self):
        data = inputs()
        data["comparison_sha256"] = "1" * 64
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_comparison_from_other_package_rejected(self):
        data = inputs()
        data["comparison_result"]["upstream_variants_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_unknown_selected_variant(self):
        with self.assertRaises(ValueError):
            select_concept(inputs(selected="V9"))

    def test_author_cannot_decide(self):
        with self.assertRaises(ValueError):
            select_concept(inputs(decider="Writer A"))

    def test_gate_checker_cannot_decide(self):
        with self.assertRaises(ValueError):
            select_concept(inputs(decider="Audience Reviewer"))

    def test_invalid_date_rejected(self):
        data = inputs()
        data["decided_on"] = "2026-13-45"
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_empty_rationale_rejected(self):
        data = inputs()
        data["decision_rationale"] = "  "
        with self.assertRaises(ValueError):
            select_concept(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["auto_pick"] = True
        with self.assertRaises(ValueError):
            select_concept(data)


if __name__ == "__main__":
    unittest.main()
