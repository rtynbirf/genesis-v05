import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_024_task_management.py")
SPEC = importlib.util.spec_from_file_location("item024", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def task(task_id, **overrides):
    data = {
        "task_id": task_id, "title": f"Task {task_id}", "status": "BACKLOG",
        "priority": "NORMAL", "owner_id": None, "dependencies": [],
        "acceptance_criteria": ["deliverable reviewed"], "evidence": [],
        "failure_policy": {"action": "MANUAL_REVIEW", "max_retries": 0, "retry_condition": ""},
    }
    data.update(overrides)
    return data


def brief(tasks=None, **overrides):
    data = {"project_id": "GENESIS-PILOT-001", "team_member_ids": ["artist-01", "producer-01"],
            "tasks": tasks if tasks is not None else [task("TASK-001")]}
    data.update(overrides)
    return data


class TaskManagementTests(unittest.TestCase):
    def test_backlog_manifest_compiles(self):
        result = MODULE.compile_task_system(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["task_count"], 1)
        self.assertEqual(result["summary"]["BACKLOG"], 1)

    def test_ready_requires_owner(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", status="READY")]))

    def test_owner_must_exist_in_roster(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", status="READY", owner_id="ghost")]))

    def test_valid_owner_for_ready(self):
        result = MODULE.compile_task_system(brief([task("T-1", status="READY", owner_id="artist-01")]))
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")

    def test_missing_dependency_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", dependencies=["MISSING"])]))

    def test_self_dependency_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", dependencies=["T-1"])]))

    def test_dependency_cycle_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("A", dependencies=["B"]), task("B", dependencies=["A"])]))

    def test_incomplete_dependency_blocks_in_progress(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([
                task("A"), task("B", status="IN_PROGRESS", owner_id="artist-01", dependencies=["A"])
            ]))

    def test_done_requires_evidence_and_acceptance(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", status="DONE", owner_id="artist-01")]))

    def test_done_with_evidence_and_criteria_valid(self):
        done = task("T-1", status="DONE", owner_id="artist-01", evidence=["review:approved"])
        self.assertEqual(MODULE.compile_task_system(brief([done]))["status"], "READY_FOR_APPROVAL")

    def test_retry_requires_bounded_count_and_condition(self):
        bad = task("T-1", failure_policy={"action": "RETRY", "max_retries": 0, "retry_condition": ""})
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([bad]))

    def test_retry_policy_accepts_explicit_bound(self):
        good = task("T-1", failure_policy={"action": "RETRY", "max_retries": 2,
                                          "retry_condition": "retry only after source file is restored"})
        self.assertEqual(MODULE.compile_task_system(brief([good]))["task_count"], 1)

    def test_invalid_due_date_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", due_at="2026-12-20T12:00:00")]))

    def test_blocked_task_prevents_approval(self):
        result = MODULE.compile_task_system(brief([task("T-1", status="BLOCKED")]))
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertEqual(result["blockers"], ["T-1"])

    def test_duplicate_task_ids_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1"), task("T-1")]))

    def test_unknown_status_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_task_system(brief([task("T-1", status="STARTED")]))

    def test_input_order_does_not_change_manifest_hash(self):
        tasks = [task("A"), task("B", dependencies=["A"])]
        first = MODULE.compile_task_system(brief(tasks))
        second = MODULE.compile_task_system(brief(list(reversed(tasks))))
        self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])

    def test_approval_locks_valid_task_register(self):
        result = MODULE.compile_task_system(brief(decision={
            "status": "APPROVED", "approved_by": "producer-01", "approved_at": "2026-12-20T14:00:00Z"
        }))
        self.assertEqual(result["status"], "LOCKED")


if __name__ == "__main__":
    unittest.main()
