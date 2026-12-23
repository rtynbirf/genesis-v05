import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_022_production_regulation.py")
SPEC = importlib.util.spec_from_file_location("item022", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "regulation_reviewed": True,
        "scope": {"included": ["Asset workflow"], "excluded": ["Payroll"], "assumptions": ["Owners supply evidence"]},
        "rules": [
            {"rule_id": "R-001", "area": "approval", "statement": "A designated approver signs each final asset.",
             "owner": "producer", "applies_to": ["final assets"], "evidence": ["approval-policy:v1"], "mandatory": True}
        ],
        "procedures": [
            {"procedure_id": "P-001", "trigger": "Asset submitted for review",
             "steps": ["Check required files", "Record decision"], "owner": "coordinator",
             "output": "Review record", "evidence": ["review-flow:v1"]}
        ],
        "escalation": {"route": ["owner", "producer"], "response_target": "Target supplied by project owner",
                       "evidence": ["escalation-map:v1"]},
    }
    data.update(overrides)
    return data


class ProductionRegulationTests(unittest.TestCase):
    def test_complete_regulation_compiles(self):
        result = MODULE.compile_production_regulation(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["rule_count"], 1)
        self.assertEqual(result["mandatory_rule_count"], 1)
        self.assertEqual(result["procedure_count"], 1)

    def test_empty_rules_blocks(self):
        self.assertEqual(MODULE.compile_production_regulation(brief(rules=[]))["status"], "NEEDS_INPUT")

    def test_empty_procedures_blocks(self):
        self.assertEqual(MODULE.compile_production_regulation(brief(procedures=[]))["status"], "NEEDS_INPUT")

    def test_unreviewed_regulation_blocks(self):
        self.assertEqual(MODULE.compile_production_regulation(brief(regulation_reviewed=False))["status"], "NEEDS_INPUT")

    def test_missing_scope_blocks(self):
        result = MODULE.compile_production_regulation(brief(scope={"included": [], "excluded": [], "assumptions": []}))
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_duplicate_rule_id_rejected(self):
        data = brief()
        data["rules"].append(dict(data["rules"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_invalid_rule_area_rejected(self):
        data = brief()
        data["rules"][0]["area"] = "unknown"
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_missing_rule_evidence_blocks(self):
        data = brief()
        data["rules"][0]["evidence"] = []
        self.assertEqual(MODULE.compile_production_regulation(data)["status"], "NEEDS_INPUT")

    def test_empty_procedure_steps_rejected(self):
        data = brief()
        data["procedures"][0]["steps"] = []
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_duplicate_procedure_id_rejected(self):
        data = brief()
        data["procedures"].append(dict(data["procedures"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_missing_escalation_evidence_blocks(self):
        data = brief()
        data["escalation"]["evidence"] = []
        self.assertEqual(MODULE.compile_production_regulation(data)["status"], "NEEDS_INPUT")

    def test_approval_locks_complete_regulation(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "2026-12-20T13:00:00+01:00"})
        self.assertEqual(MODULE.compile_production_regulation(data)["status"], "LOCKED")

    def test_incomplete_regulation_cannot_be_locked(self):
        data = brief(rules=[], decision={"status": "APPROVED", "approved_by": "producer",
                                         "approved_at": "2026-12-20T12:00:00Z"})
        self.assertEqual(MODULE.compile_production_regulation(data)["status"], "NEEDS_INPUT")

    def test_invalid_approval_timestamp_rejected(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer", "approved_at": "later"})
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_procedure_step_and_escalation_order_is_preserved(self):
        data = brief()
        data["procedures"][0]["steps"] = ["Validate", "Approve", "Validate"]
        data["escalation"]["route"] = ["team-lead", "producer", "executive"]
        result = MODULE.compile_production_regulation(data)
        self.assertEqual(result["procedures"][0]["steps"], ["Validate", "Approve"])
        self.assertEqual(result["escalation"]["route"], ["team-lead", "producer", "executive"])

    def test_unknown_procedure_field_rejected(self):
        data = brief()
        data["procedures"][0]["hidden_sla"] = "24h"
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_mandatory_must_be_boolean(self):
        data = brief()
        data["rules"][0]["mandatory"] = "yes"
        with self.assertRaises(ValueError):
            MODULE.compile_production_regulation(data)

    def test_deterministic_hash_and_order(self):
        data = brief()
        first = MODULE.compile_production_regulation(data)
        second = MODULE.compile_production_regulation(data)
        self.assertEqual(first["regulation_sha256"], second["regulation_sha256"])
        self.assertEqual(first["rules"], second["rules"])


if __name__ == "__main__":
    unittest.main()
