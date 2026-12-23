import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_014_technical_profile.py")
SPEC = importlib.util.spec_from_file_location("item014", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "technical": {
            "required_fields": [
                "video.width_px", "video.height_px", "video.frame_rate",
                "video.codec", "video.container", "audio.sample_rate_hz",
                "audio.channels", "delivery_targets",
            ],
            "video": {
                "width_px": 1920, "height_px": 1080,
                "frame_rate": {"numerator": 24, "denominator": 1},
                "codec": "H.264", "container": "MP4",
            },
            "audio": {"sample_rate_hz": 48000, "channels": 2},
            "delivery_targets": ["internal-master"],
            "notes": "Тестовый профиль; целевые платформы не предполагаются.",
        },
    }
    data.update(overrides)
    return data


class TechnicalProfileTests(unittest.TestCase):
    def test_complete_explicit_profile_ready(self):
        result = MODULE.compile_profile(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["video"]["frame_rate"], {"numerator": 24, "denominator": 1})
        self.assertEqual(len(result["profile_sha256"]), 64)

    def test_missing_required_field_blocks(self):
        data = brief()
        del data["technical"]["video"]["codec"]
        result = MODULE.compile_profile(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("video.codec", result["missing_fields"])

    def test_invalid_frame_rate_rejected(self):
        data = brief()
        data["technical"]["video"]["frame_rate"] = {"numerator": 24, "denominator": 0}
        with self.assertRaises(ValueError):
            MODULE.compile_profile(data)

    def test_aspect_ratio_conflict_requires_review(self):
        data = brief()
        data["technical"]["video"]["display_aspect_ratio"] = "4:3"
        result = MODULE.compile_profile(data)
        self.assertEqual(result["status"], "NEEDS_REVIEW")
        self.assertTrue(any("DAR" in warning for warning in result["warnings"]))

    def test_approval_requires_identity_and_timestamp(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer"})
        result = MODULE.compile_profile(data)
        self.assertEqual(result["status"], "NEEDS_REVIEW")

    def test_explicit_approval_locks_profile(self):
        data = brief(decision={
            "status": "APPROVED", "approved_by": "producer",
            "approved_at": "2026-12-19T12:00:00Z",
        })
        result = MODULE.compile_profile(data)
        self.assertEqual(result["status"], "LOCKED")
        self.assertEqual(result["approval"]["approved_by"], "producer")

    def test_unknown_technical_field_rejected(self):
        data = brief()
        data["technical"]["video"]["magic_quality"] = True
        with self.assertRaises(ValueError):
            MODULE.compile_profile(data)

    def test_deterministic_hash(self):
        data = brief()
        self.assertEqual(
            MODULE.compile_profile(data)["profile_sha256"],
            MODULE.compile_profile(data)["profile_sha256"],
        )


    def test_approval_rejects_malformed_timestamp(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer", "approved_at": "not-a-date"})
        result = MODULE.compile_profile(data)
        self.assertEqual(result["status"], "NEEDS_REVIEW")
        self.assertNotIn("approval", result)

    def test_approval_rejects_timezone_naive_timestamp(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer", "approved_at": "2026-12-19T12:00:00"})
        result = MODULE.compile_profile(data)
        self.assertEqual(result["status"], "NEEDS_REVIEW")
        self.assertNotIn("approval", result)

if __name__ == "__main__":
    unittest.main()
