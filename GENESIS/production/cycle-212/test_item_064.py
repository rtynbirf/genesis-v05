import unittest

from item_064_visual_potential import SOURCE_TITLE, check_visual_potential
from test_item_061 import package


def inputs(verdicts=None):
    pkg = package()
    verdicts = verdicts or {"V1": "PASS", "V2": "PASS", "V3": "PASS"}
    checks = []
    for vid, verdict in verdicts.items():
        if verdict == "PASS":
            checks.append({
                "variant_id": vid,
                "verdict": "PASS",
                "visual_promise_addressed": True,
                "distinctive_mechanism_addressed": True,
                "visual_notes": f"{vid} visual identity is coherent",
                "evidence_refs": [f"VIS-EVID-{vid}"],
            })
        else:
            checks.append({
                "variant_id": vid,
                "verdict": "FAIL",
                "visual_promise_addressed": False,
                "distinctive_mechanism_addressed": True,
                "findings": [f"{vid} visual promise contradicts the setting"],
                "evidence_refs": [f"VIS-EVID-{vid}"],
            })
    return {
        "variants_package": pkg,
        "variants_package_sha256": pkg["variants_sha256"],
        "checks": checks,
        "checked_by": "Art Director",
    }


class VisualPotential064Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE, "Проверка визуального потенциала.")

    def test_all_pass(self):
        self.assertEqual(check_visual_potential(inputs())["gate_status"], "PASS")

    def test_single_fail_fails_gate(self):
        result = check_visual_potential(inputs({"V1": "PASS", "V2": "FAIL", "V3": "PASS"}))
        self.assertEqual(result["gate_status"], "FAIL")
        self.assertEqual(result["per_variant"]["V2"], "FAIL")

    def test_deterministic_hash(self):
        self.assertEqual(check_visual_potential(inputs())["gate_sha256"],
                         check_visual_potential(inputs())["gate_sha256"])

    def test_sha_binding_enforced(self):
        data = inputs()
        data["variants_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_wrong_upstream_item(self):
        data = inputs()
        data["variants_package"]["item_id"] = "GEN-PROD-059"
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_missing_check(self):
        data = inputs()
        data["checks"] = data["checks"][:2]
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_unknown_variant_check(self):
        data = inputs()
        data["checks"][0]["variant_id"] = "V9"
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_waive_not_allowed(self):
        data = inputs()
        data["checks"][0]["verdict"] = "WAIVED"
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_pass_requires_visual_promise_flag(self):
        data = inputs()
        data["checks"][0]["visual_promise_addressed"] = False
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_pass_requires_mechanism_flag(self):
        data = inputs()
        data["checks"][0]["distinctive_mechanism_addressed"] = False
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_missing_flag_rejected(self):
        data = inputs()
        del data["checks"][0]["visual_promise_addressed"]
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_pass_requires_visual_notes(self):
        data = inputs()
        del data["checks"][0]["visual_notes"]
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_fail_requires_findings(self):
        data = inputs({"V1": "FAIL", "V2": "PASS", "V3": "PASS"})
        data["checks"][0]["findings"] = []
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_author_cannot_check(self):
        data = inputs()
        data["checked_by"] = "Writer A"
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_empty_evidence_rejected(self):
        data = inputs()
        data["checks"][0]["evidence_refs"] = []
        with self.assertRaises(ValueError):
            check_visual_potential(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["extra"] = 1
        with self.assertRaises(ValueError):
            check_visual_potential(data)


if __name__ == "__main__":
    unittest.main()
