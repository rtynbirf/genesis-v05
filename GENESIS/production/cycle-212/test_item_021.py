import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_021_ownership_register.py")
SPEC = importlib.util.spec_from_file_location("item021", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "team_member_ids": ["P-001", "D-001", "T-001"],
        "decisions_reviewed": True,
        "decisions": [
            {"decision_id": "DEC-001", "domain": "creative", "description": "Approve visual direction",
             "accountable": "D-001", "responsible": ["P-001"], "consulted": ["T-001"],
             "informed": [], "evidence": ["governance-map:v1"]},
        ],
    }
    data.update(overrides)
    return data


class OwnershipRegisterTests(unittest.TestCase):
    def test_complete_register_compiles(self):
        result = MODULE.compile_ownership_register(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["decision_count"], 1)
        self.assertEqual(result["accountable_assignment_count"], 1)
        self.assertEqual(result["responsible_assignment_count"], 1)

    def test_empty_register_blocks(self):
        self.assertEqual(MODULE.compile_ownership_register(brief(decisions=[]))["status"], "NEEDS_INPUT")

    def test_unreviewed_register_blocks(self):
        self.assertEqual(MODULE.compile_ownership_register(brief(decisions_reviewed=False))["status"], "NEEDS_INPUT")

    def test_unknown_member_rejected(self):
        data = brief()
        data["decisions"][0]["accountable"] = "UNKNOWN"
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_member_cannot_hold_two_raci_roles(self):
        data = brief()
        data["decisions"][0]["responsible"] = ["D-001"]
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_responsible_required(self):
        data = brief()
        data["decisions"][0]["responsible"] = []
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_duplicate_decision_id_rejected(self):
        data = brief()
        data["decisions"].append(dict(data["decisions"][0], decision_id="DEC-001"))
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_invalid_domain_rejected(self):
        data = brief()
        data["decisions"][0]["domain"] = "telepathy"
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_missing_evidence_blocks(self):
        data = brief()
        data["decisions"][0]["evidence"] = []
        self.assertEqual(MODULE.compile_ownership_register(data)["status"], "NEEDS_INPUT")

    def test_approval_locks_complete_register(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "2026-12-20T12:00:00Z"})
        self.assertEqual(MODULE.compile_ownership_register(data)["status"], "LOCKED")

    def test_incomplete_register_cannot_be_locked(self):
        data = brief(decisions=[], decision={"status": "APPROVED", "approved_by": "producer",
                                             "approved_at": "2026-12-20T12:00:00Z"})
        self.assertEqual(MODULE.compile_ownership_register(data)["status"], "NEEDS_INPUT")

    def test_invalid_approval_timestamp_rejected(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "tomorrow"})
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_duplicate_team_member_ids_rejected(self):
        data = brief(team_member_ids=["P-001", "P-001", "D-001"])
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_duplicate_raci_assignment_within_role_rejected(self):
        data = brief()
        data["decisions"][0]["responsible"] = ["P-001", "P-001"]
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_empty_accountable_rejected(self):
        data = brief()
        data["decisions"][0]["accountable"] = " "
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_consulted_and_informed_must_be_lists(self):
        data = brief()
        data["decisions"][0]["consulted"] = "T-001"
        with self.assertRaises(ValueError):
            MODULE.compile_ownership_register(data)

    def test_deterministic_hash(self):
        data = brief()
        self.assertEqual(MODULE.compile_ownership_register(data)["ownership_sha256"],
                         MODULE.compile_ownership_register(data)["ownership_sha256"])


if __name__ == "__main__":
    unittest.main()
