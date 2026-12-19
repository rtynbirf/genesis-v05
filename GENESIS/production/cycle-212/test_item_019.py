import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_019_calendar_plan.py")
SPEC = importlib.util.spec_from_file_location("item019", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "calendar": {
            "start_date": "2027-01-01", "end_date": "2027-06-30",
            "timezone": "Europe/Berlin", "working_calendar": "Monday-Friday; public holidays supplied separately",
        },
        "tasks": [
            {"task_id": "T-001", "title": "Pre-production", "start_date": "2027-01-05",
             "end_date": "2027-01-20", "owner": "producer", "status": "planned",
             "dependencies": [], "evidence": ["approved-brief:v1"]},
            {"task_id": "M-001", "title": "Pre-production gate", "start_date": "2027-01-21",
             "end_date": "2027-01-21", "owner": "director", "status": "planned",
             "dependencies": ["T-001"], "evidence": ["gate-definition:v1"], "milestone": True},
        ],
    }
    data.update(overrides)
    return data


class CalendarPlanTests(unittest.TestCase):
    def test_complete_plan_compiles(self):
        result = MODULE.compile_calendar_plan(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["task_count"], 2)
        self.assertEqual(result["milestone_count"], 1)
        self.assertEqual(result["dependency_count"], 1)

    def test_missing_tasks_blocks(self):
        self.assertEqual(MODULE.compile_calendar_plan(brief(tasks=[]))["status"], "NEEDS_INPUT")

    def test_missing_owner_or_evidence_blocks(self):
        data = brief()
        data["tasks"][0]["owner"] = ""
        data["tasks"][0]["evidence"] = []
        result = MODULE.compile_calendar_plan(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("T-001.owner", result["missing_fields"])
        self.assertIn("T-001.evidence", result["missing_fields"])

    def test_impossible_date_rejected(self):
        data = brief()
        data["tasks"][0]["start_date"] = "2027-02-30"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_task_outside_project_window_rejected(self):
        data = brief()
        data["tasks"][0]["start_date"] = "2026-12-31"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_reversed_task_interval_rejected(self):
        data = brief()
        data["tasks"][0]["start_date"] = "2027-02-01"
        data["tasks"][0]["end_date"] = "2027-01-01"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_milestone_must_be_single_date(self):
        data = brief()
        data["tasks"][1]["end_date"] = "2027-01-22"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_unknown_dependency_rejected(self):
        data = brief()
        data["tasks"][1]["dependencies"] = ["missing"]
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_dependency_date_order_enforced(self):
        data = brief()
        data["tasks"][1]["start_date"] = "2027-01-20"
        data["tasks"][1]["end_date"] = "2027-01-20"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_dependency_cycle_rejected(self):
        data = brief()
        data["tasks"][0]["dependencies"] = ["M-001"]
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_duplicate_task_id_rejected(self):
        data = brief()
        data["tasks"].append(dict(data["tasks"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_self_dependency_rejected(self):
        data = brief()
        data["tasks"][0]["dependencies"] = ["T-001"]
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_invalid_status_rejected(self):
        data = brief()
        data["tasks"][0]["status"] = "maybe"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_approval_locks_complete_plan(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "2026-12-20T10:00:00+01:00"})
        self.assertEqual(MODULE.compile_calendar_plan(data)["status"], "LOCKED")

    def test_incomplete_plan_cannot_be_locked(self):
        data = brief(tasks=[], decision={"status": "APPROVED", "approved_by": "producer",
                                         "approved_at": "2026-12-20T10:00:00Z"})
        self.assertEqual(MODULE.compile_calendar_plan(data)["status"], "NEEDS_INPUT")

    def test_invalid_approval_timezone_rejected(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "2026-12-20T10:00:00"})
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)


    def test_unknown_iana_timezone_rejected(self):
        data = brief()
        data["calendar"]["timezone"] = "Europe/Atlantis"
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_duplicate_dependencies_rejected(self):
        data = brief()
        data["tasks"][1]["dependencies"] = ["T-001", "T-001"]
        with self.assertRaises(ValueError):
            MODULE.compile_calendar_plan(data)

    def test_deterministic_hash_and_sorting(self):
        data = brief()
        first = MODULE.compile_calendar_plan(data)
        second = MODULE.compile_calendar_plan(data)
        self.assertEqual(first["plan_sha256"], second["plan_sha256"])
        self.assertEqual(first["tasks"], second["tasks"])
