import unittest

from item_062_audience_fit import SOURCE_TITLE, check_audience_fit
from test_item_061 import package


def inputs(verdicts=None):
    pkg = package()
    verdicts = verdicts or {"V1": "PASS", "V2": "PASS", "V3": "PASS"}
    checks = []
    for vid, verdict in verdicts.items():
        check = {
            "variant_id": vid,
            "verdict": verdict,
            "declared_audience": pkg["variant_brief"]["target_audience"],
            "evidence_refs": [f"AUD-EVID-{vid}"],
        }
        if verdict == "PASS":
            check["audience_alignment_notes"] = f"{vid} matches declared audience"
        else:
            check["findings"] = [f"{vid} targets a different age group"]
        checks.append(check)
    return {
        "variants_package": pkg,
        "variants_package_sha256": pkg["variants_sha256"],
        "checks": checks,
        "checked_by": "Audience Reviewer",
    }


class AudienceFit062Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE, "Проверка соответствия аудитории.")

    def test_all_pass(self):
        self.assertEqual(check_audience_fit(inputs())["gate_status"], "PASS")

    def test_single_fail_fails_gate(self):
        result = check_audience_fit(inputs({"V1": "PASS", "V2": "FAIL", "V3": "PASS"}))
        self.assertEqual(result["gate_status"], "FAIL")
        self.assertEqual(result["per_variant"]["V2"], "FAIL")

    def test_deterministic_hash(self):
        first = check_audience_fit(inputs())
        second = check_audience_fit(inputs())
        self.assertEqual(first["gate_sha256"], second["gate_sha256"])

    def test_sha_binding_enforced(self):
        data = inputs()
        data["variants_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_wrong_upstream_item(self):
        data = inputs()
        data["variants_package"]["item_id"] = "GEN-PROD-059"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_preapproved_upstream_rejected(self):
        data = inputs()
        data["variants_package"]["approval_status"] = "APPROVED"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_missing_check(self):
        data = inputs()
        data["checks"] = data["checks"][:2]
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_unknown_variant_check(self):
        data = inputs()
        data["checks"][0]["variant_id"] = "V9"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_duplicate_check(self):
        data = inputs()
        data["checks"][2]["variant_id"] = "V1"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_waive_not_allowed(self):
        data = inputs()
        data["checks"][0]["verdict"] = "WAIVED"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_declared_audience_must_restate_brief(self):
        data = inputs()
        data["checks"][0]["declared_audience"] = "Another audience"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_author_cannot_check(self):
        data = inputs()
        data["checked_by"] = "Writer A"
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_fail_requires_findings(self):
        data = inputs({"V1": "FAIL", "V2": "PASS", "V3": "PASS"})
        data["checks"][0]["findings"] = []
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_pass_requires_alignment_notes(self):
        data = inputs()
        del data["checks"][0]["audience_alignment_notes"]
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_empty_evidence_rejected(self):
        data = inputs()
        data["checks"][0]["evidence_refs"] = []
        with self.assertRaises(ValueError):
            check_audience_fit(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["waiver"] = {"reason": "not needed"}
        with self.assertRaises(ValueError):
            check_audience_fit(data)


if __name__ == "__main__":
    unittest.main()
