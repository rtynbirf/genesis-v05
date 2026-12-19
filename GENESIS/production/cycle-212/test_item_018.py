import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_018_resource_envelope.py")
SPEC = importlib.util.spec_from_file_location("item018", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def resource(**overrides):
    data = {
        "resource_id": "R-001", "category": "people", "name": "Animation team",
        "quantity": 4, "unit": "FTE", "status": "available",
        "evidence": ["staffing-plan:v1"],
    }
    data.update(overrides)
    return data


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "budget": {"status": "known", "amount": "125000.00", "currency": "EUR"},
        "resources": [resource()],
        "assumptions": ["Budget is an approved ceiling, not a cost estimate."],
    }
    data.update(overrides)
    return data


class ResourceEnvelopeTests(unittest.TestCase):
    def test_known_budget_and_available_resource(self):
        result = MODULE.compile_resource_envelope(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["budget"]["currency"], "EUR")
        self.assertEqual(result["budget"]["amount"], "125000.00")
        self.assertEqual(result["available_resource_count"], 1)

    def test_not_set_budget_blocks_even_with_resource(self):
        result = MODULE.compile_resource_envelope(brief(budget={"status": "not_set"}))
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_resource_only_requires_evidenced_available_resource(self):
        result = MODULE.compile_resource_envelope(brief(
            budget={"status": "resource_only"}, resources=[resource(status="requested")]
        ))
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertEqual(result["available_resource_count"], 0)

    def test_resource_only_accepts_confirmed_resource(self):
        result = MODULE.compile_resource_envelope(brief(budget={"status": "resource_only"}))
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")

    def test_requested_and_unavailable_are_not_available(self):
        result = MODULE.compile_resource_envelope(brief(resources=[
            resource(resource_id="R-1", status="requested"),
            resource(resource_id="R-2", status="unavailable"),
        ]))
        self.assertEqual(result["available_resource_count"], 0)
        self.assertEqual(result["requested_resource_count"], 1)
        self.assertEqual(result["unavailable_resource_count"], 1)

    def test_available_resource_requires_evidence(self):
        result = MODULE.compile_resource_envelope(brief(resources=[resource(evidence=[])]))
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("resources[0].evidence", result["missing_fields"])

    def test_known_budget_can_have_no_resources_yet(self):
        result = MODULE.compile_resource_envelope(brief(resources=[]))
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["available_resource_count"], 0)

    def test_invalid_currency_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(budget={"status": "known", "amount": 10, "currency": "EURO"}))

    def test_negative_and_nonfinite_budgets_rejected(self):
        for amount in (-1, "NaN", "Infinity"):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                MODULE.compile_resource_envelope(brief(budget={"status": "known", "amount": amount, "currency": "EUR"}))

    def test_duplicate_resource_id_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(resources=[resource(), resource()]))

    def test_invalid_resource_category_or_status_rejected(self):
        for field, value in (("category", "imaginary"), ("status", "maybe")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                MODULE.compile_resource_envelope(brief(resources=[resource(**{field: value})]))

    def test_nonpositive_or_boolean_quantity_rejected(self):
        for quantity in (0, -1, True, float("inf")):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                MODULE.compile_resource_envelope(brief(resources=[resource(quantity=quantity)]))

    def test_unknown_resource_and_budget_fields_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(resources=[resource(estimated_cost=100)]))
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(budget={"status": "known", "amount": 1, "currency": "EUR", "fx": 1}))

    def test_approval_locks_only_complete_envelope(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-20T12:00:00Z",
        })
        result = MODULE.compile_resource_envelope(data)
        self.assertEqual(result["status"], "LOCKED")
        self.assertFalse(result["approval"]["identity_verified"])

    def test_approval_does_not_lock_incomplete_envelope(self):
        data = brief(budget={"status": "not_set"}, decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-20T12:00:00Z",
        })
        self.assertEqual(MODULE.compile_resource_envelope(data)["status"], "NEEDS_INPUT")

    def test_approval_timestamp_requires_timezone(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(decision={
                "status": "APPROVED", "approved_by": "producer",
                "approved_at": "2026-12-20T12:00:00",
            }))

    def test_unknown_decision_fields_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_resource_envelope(brief(decision={"status": "PENDING", "magic": True}))

    def test_deterministic_hash_and_resource_order(self):
        first = MODULE.compile_resource_envelope(brief(resources=[
            resource(resource_id="R-2"), resource(resource_id="R-1")
        ]))
        second = MODULE.compile_resource_envelope(brief(resources=[
            resource(resource_id="R-1"), resource(resource_id="R-2")
        ]))
        self.assertEqual(first["envelope_sha256"], second["envelope_sha256"])


if __name__ == "__main__":
    unittest.main()
