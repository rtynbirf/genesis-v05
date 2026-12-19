import unittest

from GENESIS.production.stages.stage_01_project_charter import (
    HUMAN_GATE_IDS, build_project_charter, validate_project_charter,
)


def valid_payload():
    return {
        "product_type": "educational video",
        "primary_goal": "Explain a scientific principle to children",
        "target_audience": "Children and their families",
        "age_group": "6–9",
        "viewing_platform": "YouTube",
        "distribution_formats": ["YouTube"],
        "genre": "educational adventure",
        "subgenres": ["science", "comedy"],
        "artistic_concept": "A curious journey through a visual science world",
        "emotional_intent": "Wonder and confidence",
        "content_purpose": "education",
        "duration_seconds": 260,
        "series_structure": {"applicability": "not_applicable", "reason": "Single standalone video"},
        "technical_specs": {"width": 1280, "height": 720, "fps": 24},
        "production_methods": ["2D", "motion graphics"],
        "scope": {"visual_scale": "compact", "narrative_scale": "single story"},
        "constraints": [],
        "budget_resources": {"resource_model": "available internal tools and time"},
        "schedule": {"milestones": ["preproduction", "production", "delivery"]},
        "team": ["director", "animation agent", "sound agent"],
        "decision_owners": {"creative": "human producer", "technical": "technical lead"},
        "production_regulation": {"version": "1.0", "rules": ["source traceability"]},
        "project_structure": {"root": "GENESIS/projects/example", "id_pattern": "GEN-{project}-{asset}"},
        "task_management": {"system": "GitHub Issues", "work_packages": 17},
        "version_control": {"system": "Git", "branch_policy": "isolated branches and PRs"},
        "storage_policy": {"source_assets": "versioned repository", "renders": "artifact storage"},
        "approval_rules": {"creative": "human approval", "release": "human approval"},
        "quality_control": {"automated": ["technical checks"], "human": ["creative review"]},
        "change_log_policy": {"record": "append-only decision log"},
        "acceptance_criteria": {"video": ["verified duration", "audio present", "picture present"]},
    }


class Stage01ProjectCharterTests(unittest.TestCase):
    def test_complete_payload_waits_for_human_gates(self):
        charter = build_project_charter(valid_payload())
        self.assertEqual(charter["status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(charter["pending_human_approvals"], sorted(HUMAN_GATE_IDS))
        self.assertEqual(charter["validation_issues"], [])
        self.assertEqual(len(charter["sha256"]), 64)

    def test_all_human_approvals_unlock_integration(self):
        approvals = {
            str(number): {"approved": True, "approver": "authorized-producer", "decision_id": f"DEC-{number}"}
            for number in HUMAN_GATE_IDS
        }
        charter = build_project_charter(valid_payload(), approvals)
        self.assertEqual(charter["status"], "READY_FOR_INTEGRATION")
        self.assertEqual(charter["pending_human_approvals"], [])

    def test_missing_and_invalid_fields_are_reported_by_source_id(self):
        payload = valid_payload()
        del payload["technical_specs"]
        payload["duration_seconds"] = 0
        issues = validate_project_charter(payload)
        self.assertIn((14, "MISSING"), [(i.source_number, i.code) for i in issues])
        self.assertIn((12, "INVALID_TYPE_OR_VALUE"), [(i.source_number, i.code) for i in issues])

    def test_series_requires_episode_and_season_counts(self):
        payload = valid_payload()
        payload["product_type"] = "series"
        payload["series_structure"] = {"applicability": "not_applicable", "reason": "not sure"}
        issues = validate_project_charter(payload)
        self.assertIn((13, "CONTRADICTION"), [(i.source_number, i.code) for i in issues])

    def test_approval_cannot_be_fabricated_from_boolean_alone(self):
        approvals = {str(number): {"approved": True} for number in HUMAN_GATE_IDS}
        charter = build_project_charter(valid_payload(), approvals)
        self.assertEqual(charter["status"], "NEEDS_INPUT")
        self.assertTrue(any(i["code"] == "INVALID_APPROVAL_EVIDENCE" for i in charter["validation_issues"]))


if __name__ == "__main__":
    unittest.main()
