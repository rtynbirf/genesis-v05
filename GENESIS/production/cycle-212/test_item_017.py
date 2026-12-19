import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_017_constraints_register.py")
SPEC = importlib.util.spec_from_file_location("item017", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "constraints_reviewed": True,
        "constraints": [{
            "constraint_id": "C-001",
            "category": "schedule",
            "kind": "hard",
            "severity": "high",
            "description": "Съёмочная площадка доступна только в согласованные даты.",
            "evidence": ["booking:studio-2027-01"],
            "response": "Закрепить календарь и резервную дату.",
            "owner": "production-manager",
        }],
    }
    data.update(overrides)
    return data


class ConstraintsRegisterTests(unittest.TestCase):
    def test_complete_constraint_register(self):
        result = MODULE.compile_constraints_register(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["summary"]["total"], 1)
        self.assertEqual(result["summary"]["hard"], 1)

    def test_reviewed_empty_register_is_valid(self):
        result = MODULE.compile_constraints_register(brief(constraints=[]))
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["summary"]["total"], 0)

    def test_unreviewed_empty_register_blocks(self):
        result = MODULE.compile_constraints_register(brief(constraints=[], constraints_reviewed=False))
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_missing_evidence_blocks(self):
        data = brief()
        data["constraints"][0]["evidence"] = []
        result = MODULE.compile_constraints_register(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_duplicate_ids_rejected(self):
        data = brief()
        data["constraints"].append(dict(data["constraints"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_constraints_register(data)

    def test_invalid_category_rejected(self):
        data = brief()
        data["constraints"][0]["category"] = "telepathy"
        with self.assertRaises(ValueError):
            MODULE.compile_constraints_register(data)

    def test_critical_hard_constraint_requires_review(self):
        data = brief()
        data["constraints"][0]["severity"] = "critical"
        result = MODULE.compile_constraints_register(data)
        self.assertEqual(result["status"], "NEEDS_REVIEW")

    def test_approval_locks_only_clear_register(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        result = MODULE.compile_constraints_register(data)
        self.assertEqual(result["status"], "LOCKED")

    def test_deterministic_hash(self):
        data = brief()
        self.assertEqual(
            MODULE.compile_constraints_register(data)["register_sha256"],
            MODULE.compile_constraints_register(data)["register_sha256"],
        )


if __name__ == "__main__":
    unittest.main()
