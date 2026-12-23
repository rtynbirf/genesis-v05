import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_015_production_method.py")
SPEC = importlib.util.spec_from_file_location("item015", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(method="3d", **overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "production_method": {
            "primary": method,
            "rationale": "Явное решение в тестовом Project Brief.",
        },
    }
    data.update(overrides)
    return data


class ProductionMethodTests(unittest.TestCase):
    def test_all_six_source_methods_are_supported(self):
        for method in ("2d", "3d", "stop_motion", "hybrid", "motion_graphics", "mixed"):
            if method in ("hybrid", "mixed"):
                mode = "integrated" if method == "hybrid" else "sequence_based"
                data = brief(method, production_method={
                    "primary": method, "components": ["2d", "3d"],
                    "composition_mode": mode, "rationale": "Explicit human choice.",
                })
            else:
                data = brief(method)
            self.assertEqual(MODULE.compile_method_profile(data)["status"], "READY_FOR_APPROVAL")

    def test_no_method_is_inferred(self):
        data = brief()
        del data["production_method"]["primary"]
        result = MODULE.compile_method_profile(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("production_method.primary", result["missing_fields"])

    def test_hybrid_requires_two_distinct_components(self):
        data = brief("hybrid", production_method={
            "primary": "hybrid", "components": ["3d"],
            "composition_mode": "integrated", "rationale": "Explicit.",
        })
        result = MODULE.compile_method_profile(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_mixed_requires_sequence_based_composition(self):
        data = brief("mixed", production_method={
            "primary": "mixed", "components": ["2d", "3d"],
            "composition_mode": "integrated", "rationale": "Explicit.",
        })
        with self.assertRaises(ValueError):
            MODULE.compile_method_profile(data)

    def test_duplicate_components_rejected(self):
        data = brief("hybrid", production_method={
            "primary": "hybrid", "components": ["2d", "2d"],
            "composition_mode": "integrated", "rationale": "Explicit.",
        })
        with self.assertRaises(ValueError):
            MODULE.compile_method_profile(data)

    def test_concrete_method_cannot_have_components(self):
        data = brief("3d", production_method={
            "primary": "3d", "components": ["2d"], "rationale": "Explicit.",
        })
        with self.assertRaises(ValueError):
            MODULE.compile_method_profile(data)

    def test_approval_requires_identity_and_timezone_timestamp(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer"})
        with self.assertRaises(ValueError):
            MODULE.compile_method_profile(data)

    def test_approval_locks_only_complete_profile(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        result = MODULE.compile_method_profile(data)
        self.assertEqual(result["status"], "LOCKED")
        self.assertFalse(result["approval"]["identity_verified"])

    def test_approval_does_not_lock_incomplete_profile(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        del data["production_method"]["rationale"]
        result = MODULE.compile_method_profile(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_invalid_method_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_method_profile(brief("guess"))

    def test_deterministic_hash(self):
        data = brief("hybrid", production_method={
            "primary": "hybrid", "components": ["3d", "2d"],
            "composition_mode": "integrated", "rationale": "Explicit.",
        })
        first = MODULE.compile_method_profile(data)
        second = MODULE.compile_method_profile(data)
        self.assertEqual(first["profile_sha256"], second["profile_sha256"])


if __name__ == "__main__":
    unittest.main()
