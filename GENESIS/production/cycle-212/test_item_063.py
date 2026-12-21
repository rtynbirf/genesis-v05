import unittest

from item_063_dramatic_potential import SOURCE_TITLE, check_dramatic_potential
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
                "conflict_grounding": "necessity",
                "stakes": f"{vid} stakes the town's future",
                "evidence_refs": [f"DRAMA-EVID-{vid}"],
            })
        else:
            checks.append({
                "variant_id": vid,
                "verdict": "FAIL",
                "findings": [f"{vid} conflict resolution is arbitrary"],
                "evidence_refs": [f"DRAMA-EVID-{vid}"],
            })
    return {
        "variants_package": pkg,
        "variants_package_sha256": pkg["variants_sha256"],
        "checks": checks,
        "checked_by": "Dramaturg",
    }


class DramaticPotential063Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE, "Проверка драматургического потенциала.")

    def test_all_pass(self):
        self.assertEqual(check_dramatic_potential(inputs())["gate_status"], "PASS")

    def test_single_fail_fails_gate(self):
        result = check_dramatic_potential(inputs({"V1": "PASS", "V2": "FAIL", "V3": "PASS"}))
        self.assertEqual(result["gate_status"], "FAIL")
        self.assertEqual(result["per_variant"]["V2"], "FAIL")

    def test_deterministic_hash(self):
        self.assertEqual(check_dramatic_potential(inputs())["gate_sha256"],
                         check_dramatic_potential(inputs())["gate_sha256"])

    def test_sha_binding_enforced(self):
        data = inputs()
        data["variants_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_wrong_upstream_item(self):
        data = inputs()
        data["variants_package"]["item_id"] = "GEN-PROD-059"
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_missing_check(self):
        data = inputs()
        data["checks"] = data["checks"][:2]
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_unknown_variant_check(self):
        data = inputs()
        data["checks"][0]["variant_id"] = "V9"
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_waive_not_allowed(self):
        data = inputs()
        data["checks"][0]["verdict"] = "WAIVED"
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_pass_requires_grounding(self):
        data = inputs()
        del data["checks"][0]["conflict_grounding"]
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_invalid_grounding_rejected(self):
        data = inputs()
        data["checks"][0]["conflict_grounding"] = "luck"
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_probability_grounding_valid(self):
        data = inputs()
        data["checks"][0]["conflict_grounding"] = "probability"
        self.assertEqual(check_dramatic_potential(data)["gate_status"], "PASS")

    def test_pass_requires_stakes(self):
        data = inputs()
        del data["checks"][0]["stakes"]
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_fail_requires_findings(self):
        data = inputs({"V1": "FAIL", "V2": "PASS", "V3": "PASS"})
        data["checks"][0]["findings"] = []
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_author_cannot_check(self):
        data = inputs()
        data["checked_by"] = "Writer A"
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_empty_evidence_rejected(self):
        data = inputs()
        data["checks"][0]["evidence_refs"] = []
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["extra"] = True
        with self.assertRaises(ValueError):
            check_dramatic_potential(data)


if __name__ == "__main__":
    unittest.main()
