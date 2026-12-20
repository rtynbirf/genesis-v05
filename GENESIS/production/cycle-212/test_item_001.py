import importlib.util
import sys
import unittest
from pathlib import Path

PATH = Path(__file__).with_name("item_001_format_classifier.py")
SPEC = importlib.util.spec_from_file_location("item001", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def series_brief(**overrides):
    data = {
        "project_id": "apo-chemu",
        "entity_scope": "SERIES",
        "work_type": "ANIMATED_SERIES",
        "production_medium": "UNDECIDED",
        "distribution": ["YOUTUBE"],
        "primary_purpose": "EDUCATION",
        "episode_count": None,
        "season_count": None,
        "episode_count_policy": "OPEN_ENDED",
        "is_episode": False,
        "episodic": True,
        "decision": None,
    }
    data.update(overrides)
    return data


def episode_brief(**overrides):
    data = {
        "project_id": "apo-chemu",
        "entity_scope": "EPISODE",
        "work_type": "SERIES_EPISODE",
        "production_medium": "UNDECIDED",
        "distribution": ["YOUTUBE"],
        "primary_purpose": "EDUCATION",
        "duration_minutes": 260 / 60,
        "is_episode": True,
        "episodic": True,
        "series_id": "apo-chemu",
        "episode_id": "apo-chemu-001",
        "decision": None,
    }
    data.update(overrides)
    return data


class WorkTypeTests(unittest.TestCase):
    def test_series_is_not_collapsed_into_educational_video(self):
        result = MODULE.classify(series_brief())
        self.assertEqual(result.work_type, "ANIMATED_SERIES")
        self.assertEqual(result.entity_scope, "SERIES")
        self.assertEqual(result.project_id, "apo-chemu")
        self.assertEqual(result.series_id, "apo-chemu")
        self.assertTrue(result.episodic)
        self.assertFalse(result.is_episode)

    def test_open_ended_series_does_not_invent_episode_total(self):
        result = MODULE.classify(series_brief())
        self.assertIsNone(result.episode_count)
        self.assertEqual(result.episode_count_policy, "OPEN_ENDED")
        self.assertEqual(result.status, "READY_FOR_APPROVAL")

    def test_undecided_medium_does_not_block_work_type(self):
        result = MODULE.classify(series_brief())
        self.assertEqual(result.status, "READY_FOR_APPROVAL")
        self.assertIn("production_medium", result.open_profile_fields)

    def test_project_id_is_preserved_in_episode_record(self):
        result = MODULE.classify(episode_brief())
        self.assertEqual(result.project_id, "apo-chemu")

    def test_episode_is_separate_child_unit(self):
        result = MODULE.classify(episode_brief())
        self.assertEqual(result.work_type, "SERIES_EPISODE")
        self.assertEqual(result.entity_scope, "EPISODE")
        self.assertEqual(result.series_id, "apo-chemu")
        self.assertEqual(result.episode_id, "apo-chemu-001")

    def test_education_purpose_does_not_override_series_scope(self):
        result = MODULE.classify(series_brief(work_type=None))
        self.assertEqual(result.work_type, "ANIMATED_SERIES")

    def test_explicit_work_type_is_preserved(self):
        result = MODULE.classify(series_brief(work_type="ANIMATED_SERIES"))
        self.assertEqual(result.work_type, "ANIMATED_SERIES")

    def test_parent_series_cannot_be_episode(self):
        result = MODULE.classify(series_brief(is_episode=True))
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertTrue(any("parent series" in item for item in result.warnings))

    def test_series_and_non_episodic_flag_conflict(self):
        result = MODULE.classify(series_brief(episodic=False))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_series_scope_conflicts_with_standalone_type(self):
        result = MODULE.classify(series_brief(work_type="EDUCATIONAL_VIDEO"))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_episode_cannot_be_marked_not_episode(self):
        result = MODULE.classify(episode_brief(is_episode=False))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_episode_requires_parent_series_id(self):
        result = MODULE.classify(episode_brief(series_id=None))
        self.assertEqual(result.status, "NEEDS_INPUT")
        self.assertTrue(any("series_id" in item for item in result.required_followups))

    def test_episode_requires_stable_episode_id(self):
        result = MODULE.classify(episode_brief(episode_id=None))
        self.assertEqual(result.status, "NEEDS_INPUT")

    def test_fixed_series_requires_episode_count(self):
        result = MODULE.classify(series_brief(episode_count_policy="FIXED"))
        self.assertEqual(result.status, "NEEDS_INPUT")

    def test_unspecified_series_count_policy_requires_decision(self):
        result = MODULE.classify(series_brief(episode_count_policy="UNSPECIFIED"))
        self.assertEqual(result.status, "NEEDS_INPUT")

    def test_open_ended_policy_rejects_fixed_count(self):
        result = MODULE.classify(series_brief(episode_count=12))
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_unknown_count_policy_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(episode_count_policy="WHATEVER"))

    def test_invalid_work_type_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(work_type="MAGIC"))

    def test_invalid_scope_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(entity_scope="SEASON"))

    def test_invalid_medium_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(production_medium="MAGIC"))

    def test_negative_duration_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(episode_brief(duration_minutes=-1))

    def test_boolean_episode_count_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(episode_count=True))

    def test_invalid_distribution_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(distribution=["YOUTUBE", "MOON"]))

    def test_no_approval_means_not_locked(self):
        result = MODULE.classify(series_brief())
        self.assertEqual(result.status, "READY_FOR_APPROVAL")
        self.assertIsNone(result.decision)

    def test_approval_requires_timezone_aware_timestamp(self):
        decision = {"status": "APPROVED", "approved_by": "Producer", "approved_at": "2026-12-20T12:00:00Z"}
        result = MODULE.classify(series_brief(decision=decision))
        self.assertEqual(result.status, "LOCKED")

    def test_impossible_approval_timestamp_does_not_lock(self):
        decision = {"status": "APPROVED", "approved_by": "Producer", "approved_at": "2026-02-30T12:00:00Z"}
        result = MODULE.classify(series_brief(decision=decision))
        self.assertNotEqual(result.status, "LOCKED")

    def test_approval_without_actor_does_not_lock(self):
        decision = {"status": "APPROVED", "approved_by": "", "approved_at": "2026-12-20T12:00:00Z"}
        result = MODULE.classify(series_brief(decision=decision))
        self.assertNotEqual(result.status, "LOCKED")

    def test_deterministic_output(self):
        self.assertEqual(MODULE.classify(series_brief()), MODULE.classify(series_brief()))

    def test_legacy_standalone_education(self):
        result = MODULE.classify({"project_id": "standalone-1", "primary_purpose": "EDUCATION", "production_medium": "ANIMATION_2D", "distribution": ["YOUTUBE"], "duration_minutes": 5})
        self.assertEqual(result.work_type, "EDUCATIONAL_VIDEO")
        self.assertEqual(result.entity_scope, "STANDALONE")

    def test_invalid_boolean_episode_flag_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(is_episode="false"))

    def test_fractional_episode_count_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(series_brief(episode_count=1.5))

    def test_missing_project_id_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify({"entity_scope": "SERIES"})

    def test_malformed_brief_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.classify(["not", "an", "object"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
