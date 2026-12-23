import unittest

from item_066_series_potential import SOURCE_TITLE, check_series_potential
from test_item_061 import package


def inputs(series_planned=True, verdicts=None):
    pkg = package()
    data = {
        "variants_package": pkg,
        "variants_package_sha256": pkg["variants_sha256"],
        "series_planned": series_planned,
        "waiver": None,
        "checks": [],
        "checked_by": None,
    }
    if series_planned:
        verdicts = verdicts or {"V1": "PASS", "V2": "PASS", "V3": "PASS"}
        checks = []
        for vid, verdict in verdicts.items():
            if verdict == "PASS":
                checks.append({
                    "variant_id": vid,
                    "verdict": "PASS",
                    "serial_engine": f"{vid} regenerates its pairing puzzle per episode",
                    "evidence_refs": [f"SERIES-EVID-{vid}"],
                })
            else:
                checks.append({
                    "variant_id": vid,
                    "verdict": "FAIL",
                    "findings": [f"{vid} resolves completely; nothing recurs"],
                    "evidence_refs": [f"SERIES-EVID-{vid}"],
                })
        data["checks"] = checks
        data["checked_by"] = "Development Producer"
    else:
        data["waiver"] = {
            "reason": "Standalone short film; franchise not planned for this intent",
            "authority": "Head of Development",
        }
    return data


class SeriesPotential066Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(
            SOURCE_TITLE,
            "Проверка возможности развития идеи в серию или франшизу, "
            "если это предусмотрено.")

    def test_planned_all_pass(self):
        result = check_series_potential(inputs())
        self.assertEqual(result["gate_status"], "PASS")
        self.assertTrue(result["applicable"])

    def test_planned_single_fail(self):
        result = check_series_potential(
            inputs(verdicts={"V1": "PASS", "V2": "FAIL", "V3": "PASS"}))
        self.assertEqual(result["gate_status"], "FAIL")

    def test_not_planned_is_waived(self):
        result = check_series_potential(inputs(series_planned=False))
        self.assertEqual(result["gate_status"], "WAIVED")
        self.assertFalse(result["applicable"])
        self.assertIn("authority", result["waiver"])
        self.assertIn("reason", result["waiver"])

    def test_waived_is_never_pass_semantics(self):
        result = check_series_potential(inputs(series_planned=False))
        self.assertNotEqual(result["gate_status"], "PASS")
        self.assertNotIn("per_variant", result)

    def test_waiver_requires_reason_and_authority(self):
        data = inputs(series_planned=False)
        del data["waiver"]["authority"]
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_waiver_with_checks_rejected(self):
        data = inputs(series_planned=False)
        data["checks"] = inputs()["checks"]
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_planned_with_waiver_rejected(self):
        data = inputs()
        data["waiver"] = {"reason": "r", "authority": "a"}
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_series_planned_must_be_boolean(self):
        data = inputs()
        data["series_planned"] = "yes"
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_deterministic_hash(self):
        self.assertEqual(check_series_potential(inputs())["gate_sha256"],
                         check_series_potential(inputs())["gate_sha256"])

    def test_deterministic_hash_waived(self):
        self.assertEqual(check_series_potential(inputs(series_planned=False))["gate_sha256"],
                         check_series_potential(inputs(series_planned=False))["gate_sha256"])

    def test_sha_binding_enforced(self):
        data = inputs()
        data["variants_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_wrong_upstream_item(self):
        data = inputs()
        data["variants_package"]["item_id"] = "GEN-PROD-059"
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_missing_check_when_planned(self):
        data = inputs()
        data["checks"] = data["checks"][:2]
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_unknown_variant_check(self):
        data = inputs()
        data["checks"][0]["variant_id"] = "V9"
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_pass_requires_serial_engine(self):
        data = inputs()
        del data["checks"][0]["serial_engine"]
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_fail_requires_findings(self):
        data = inputs(verdicts={"V1": "FAIL", "V2": "PASS", "V3": "PASS"})
        data["checks"][0]["findings"] = []
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_author_cannot_check(self):
        data = inputs()
        data["checked_by"] = "Writer A"
        with self.assertRaises(ValueError):
            check_series_potential(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["extra"] = 1
        with self.assertRaises(ValueError):
            check_series_potential(data)


if __name__ == "__main__":
    unittest.main()
