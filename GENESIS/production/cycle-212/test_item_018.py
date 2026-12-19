import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_018_resource_envelope.py")
SPEC = importlib.util.spec_from_file_location("item018", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "budget": {"status": "known", "amount": "125000.00", "currency": "EUR"},
        "resources": [{
            "resource_id": "R-001", "category": "people", "name": "Animation team",
            "quantity": 4, "unit": "FTE", "status": "available",
            "evidence": ["staffing-plan:v1"],
        }],
        "assumptions": ["Budget is an approved ceiling, not a cost estimate."],
    }
    data.update(overrides)
    return data


class ResourceEnvelopeTests(unittest.TestCase):
    def test_known_budget_and_available_resource(self):
        result = MODULE.compile_resource_envelope(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["budget"]["currency"], "EUR")
        self.assertEqual(result["available_resource_count"], 1)

    def test_not_set_budget_blocks(self):
        result = MODULE.compile_resource_envelope(brief(budget={"status": "not_set"}))
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_requested_resource_not_available(self):
        resources = [dict(brief()["resources"][0], status="requested")]
        result = MODULE.compile_resource_envelope(brief(budget={"status": "resource_only"}, resources=resources))
        self.assertEqual(result["available_resource_count"], 0)
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_invalid_currency_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(budget={"status": "known", "amount": 10, "currency": "EURO"}))

    def test_negative_budget_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(budget={"status": "known", "amount": -1, "currency": "EUR"}))

    def test_duplicate_resource_id_rejected(self):
        resources = brief()["resources"]
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(resources=resources + resources))

    def test_unavailable_not_counted_as_available(self):
        resources = [dict(brief()["resources"][0], status="unavailable")]
        result = MODULE.compile_resource_envelope(brief(resources=resources))
        self.assertEqual(result["available_resource_count"], 0)
        self.assertEqual(result["unavailable_resource_count"], 1)

    def test_approval_locks_complete_envelope(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        self.assertEqual(MODULE.compile_resource_envelope(data)["status"], "LOCKED")

    def test_deterministic_hash(self):
        data = brief()
        self.assertEqual(
            MODULE.compile_resource_envelope(data)["envelope_sha256"],
            MODULE.compile_resource_envelope(data)["envelope_sha256"],
        )


if __name__ == "__main__":
    unittest.main()
