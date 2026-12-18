import unittest

from read_only_adapter import AdapterError, normalize_pipeline


def sample():
    return {
        "schema": "genesis-production-pipeline",
        "version": "1.5",
        "updated": "2026-12-17",
        "channel": "А ПОЧЕМУ?",
        "tz": "PRODUCTION_TZ_ADDENDUM_v1_1.md",
        "roadmap": "ROADMAP_v1.1.md",
        "gates_doc": "PRODUCTION_GATES_G0_G7.md",
        "validator": "validate_pipeline.py",
        "rules": ["PASS requires evidence", "signoff is separate"],
        "products": {
            "ep-001": {
                "title": "Pilot",
                "tz_code": "TZ-1",
                "gates": {
                    f"G{i}": {
                        "status": "BLOCKED" if i == 6 else "PASS",
                        "evidence": ["proof.md"] if i < 7 else [],
                        "signoff": None,
                    }
                    for i in range(8)
                },
            }
        },
    }


class AdapterTests(unittest.TestCase):
    def test_normalizes_and_preserves_unapproved_pass(self):
        result = normalize_pipeline(sample(), source_ref="abc123")
        self.assertEqual(result["schema"], "aaps.genesis-observation")
        self.assertEqual(result["observation_mode"], "read_only")
        self.assertEqual(result["source"]["source_artifacts"]["tz"], "PRODUCTION_TZ_ADDENDUM_v1_1.md")
        self.assertEqual(len(result["source"]["source_artifacts"]["rules"]), 2)
        gates = result["products"][0]["gates"]
        self.assertEqual(len(gates), 8)
        self.assertEqual(gates[0]["status"], "PASS")
        self.assertIsNone(gates[0]["human_signoff"])
        self.assertTrue(result["policy"]["pass_does_not_imply_human_signoff"])

    def test_rejects_unknown_status(self):
        data = sample()
        data["products"]["ep-001"]["gates"]["G0"]["status"] = "APPROVED"
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_missing_gate(self):
        data = sample()
        del data["products"]["ep-001"]["gates"]["G4"]
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_empty_source_ref(self):
        with self.assertRaises(AdapterError):
            normalize_pipeline(sample(), source_ref=" ")

    def test_rejects_malformed_rules(self):
        data = sample()
        data["rules"] = "PASS requires evidence"
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_unknown_gate_key(self):
        data = sample()
        data["products"]["ep-001"]["gates"]["G8"] = {"status": "PASS"}
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_unhashable_status_without_leaking_type_error(self):
        data = sample()
        data["products"]["ep-001"]["gates"]["G0"]["status"] = ["PASS"]
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_non_string_gate_metadata(self):
        data = sample()
        data["products"]["ep-001"]["gates"]["G0"]["who"] = {"agent": "x"}
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_non_string_evidence(self):
        data = sample()
        data["products"]["ep-001"]["gates"]["G0"]["evidence"] = [42]
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_non_string_product_ids(self):
        data = sample()
        data["products"][7] = data["products"].pop("ep-001")
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")

    def test_rejects_duplicate_evidence_paths(self):
        data = sample()
        data["products"]["ep-001"]["gates"]["G0"]["evidence"] = ["proof.md", "proof.md"]
        with self.assertRaises(AdapterError):
            normalize_pipeline(data, source_ref="abc123")


if __name__ == "__main__":
    unittest.main()
