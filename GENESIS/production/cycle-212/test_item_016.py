import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_016_scale_profile.py")
SPEC = importlib.util.spec_from_file_location("item016", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "scale": {
            "visual": "global",
            "narrative": "feature",
            "visual_scope": "Несколько стран и природных сред.",
            "narrative_scope": "История одного героя на протяжении нескольких лет.",
            "rationale": "Масштаб утверждён в режиссёрской концепции.",
            "constraints": ["Локации будут уточнены в breakdown."],
        },
    }
    data.update(overrides)
    return data


class ScaleProfileTests(unittest.TestCase):
    def test_complete_scale_is_ready(self):
        result = MODULE.compile_scale_profile(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["visual_scale"], "global")
        self.assertEqual(result["narrative_scale"], "feature")

    def test_visual_and_narrative_scales_are_independent(self):
        result = MODULE.compile_scale_profile(brief())
        self.assertNotEqual(result["visual_scale"], result["narrative_scale"])

    def test_missing_scope_blocks(self):
        data = brief()
        del data["scale"]["visual_scope"]
        result = MODULE.compile_scale_profile(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("scale.visual_scope", result["missing_fields"])

    def test_unknown_visual_scale_rejected(self):
        data = brief()
        data["scale"]["visual"] = "planetary"
        with self.assertRaises(ValueError):
            MODULE.compile_scale_profile(data)

    def test_unknown_narrative_scale_rejected(self):
        data = brief()
        data["scale"]["narrative"] = "infinite"
        with self.assertRaises(ValueError):
            MODULE.compile_scale_profile(data)

    def test_invalid_approval_timestamp_rejected(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer", "approved_at": "yesterday"})
        with self.assertRaises(ValueError):
            MODULE.compile_scale_profile(data)

    def test_approval_locks_complete_profile(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        result = MODULE.compile_scale_profile(data)
        self.assertEqual(result["status"], "LOCKED")
        self.assertFalse(result["approval"]["identity_verified"])

    def test_approval_does_not_lock_incomplete_profile(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        del data["scale"]["rationale"]
        result = MODULE.compile_scale_profile(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_deterministic_hash(self):
        data = brief()
        self.assertEqual(
            MODULE.compile_scale_profile(data)["profile_sha256"],
            MODULE.compile_scale_profile(data)["profile_sha256"],
        )


if __name__ == "__main__":
    unittest.main()
