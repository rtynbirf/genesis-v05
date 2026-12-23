import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_020_team_roster.py")
SPEC = importlib.util.spec_from_file_location("item020", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "team_reviewed": True,
        "members": [
            {"member_id": "P-001", "display_name": "Production lead", "member_type": "human",
             "role": "producer", "responsibilities": ["Schedule and approvals"],
             "skills": ["production"], "availability": "confirmed", "evidence": ["staffing:v1"]},
            {"member_id": "A-001", "display_name": "Asset tracking agent", "member_type": "automated_agent",
             "role": "asset-coordinator", "responsibilities": ["Track asset status"],
             "skills": ["workflow-automation"], "availability": "planned", "evidence": ["agent-spec:v1"]},
        ],
    }
    data.update(overrides)
    return data


class TeamRosterTests(unittest.TestCase):
    def test_complete_roster_compiles(self):
        result = MODULE.compile_team_roster(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["member_count"], 2)
        self.assertEqual(result["confirmed_count"], 1)
        self.assertEqual(result["planned_count"], 1)

    def test_empty_roster_blocks(self):
        result = MODULE.compile_team_roster(brief(members=[]))
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_unreviewed_roster_blocks(self):
        result = MODULE.compile_team_roster(brief(team_reviewed=False))
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_missing_role_responsibilities_evidence_blocks(self):
        data = brief()
        data["members"][0]["role"] = ""
        data["members"][0]["responsibilities"] = []
        data["members"][0]["evidence"] = []
        result = MODULE.compile_team_roster(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("P-001.role", result["missing_fields"])
        self.assertIn("P-001.responsibilities", result["missing_fields"])
        self.assertIn("P-001.evidence", result["missing_fields"])

    def test_duplicate_member_id_rejected(self):
        data = brief()
        data["members"].append(dict(data["members"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_invalid_member_type_rejected(self):
        data = brief()
        data["members"][0]["member_type"] = "robot"
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_invalid_availability_rejected(self):
        data = brief()
        data["members"][0]["availability"] = "maybe"
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_unavailable_not_counted_as_confirmed(self):
        data = brief()
        data["members"][0]["availability"] = "unavailable"
        result = MODULE.compile_team_roster(data)
        self.assertEqual(result["confirmed_count"], 0)
        self.assertEqual(result["unavailable_count"], 1)

    def test_approval_locks_complete_roster(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "2026-12-20T11:00:00+01:00"})
        self.assertEqual(MODULE.compile_team_roster(data)["status"], "LOCKED")

    def test_incomplete_roster_cannot_be_locked(self):
        data = brief(members=[], decision={"status": "APPROVED", "approved_by": "producer",
                                           "approved_at": "2026-12-20T10:00:00Z"})
        self.assertEqual(MODULE.compile_team_roster(data)["status"], "NEEDS_INPUT")

    def test_invalid_approval_timestamp_rejected(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "not-a-date"})
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_responsibility_and_skill_order_is_preserved(self):
        data = brief()
        data["members"][0]["responsibilities"] = ["Approve", "Schedule", "Approve"]
        data["members"][0]["skills"] = ["Story", "Budget", "Story"]
        result = MODULE.compile_team_roster(data)
        producer = next(x for x in result["members"] if x["member_id"] == "P-001")
        self.assertEqual(producer["responsibilities"], ["Approve", "Schedule"])
        self.assertEqual(producer["skills"], ["Story", "Budget"])

    def test_malformed_responsibilities_rejected(self):
        data = brief()
        data["members"][0]["responsibilities"] = "not-a-list"
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_unknown_member_field_rejected(self):
        data = brief()
        data["members"][0]["unverified_capacity"] = 100
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_team_reviewed_must_be_boolean(self):
        data = brief(team_reviewed="true")
        with self.assertRaises(ValueError):
            MODULE.compile_team_roster(data)

    def test_deterministic_hash_and_sort(self):
        data = brief()
        first = MODULE.compile_team_roster(data)
        second = MODULE.compile_team_roster(data)
        self.assertEqual(first["roster_sha256"], second["roster_sha256"])
        self.assertEqual(first["members"], second["members"])


if __name__ == "__main__":
    unittest.main()
