import unittest

from GENESIS.production.stages.stage_02_research_package import (
    build_research_package, validate_research_inputs,
)


def valid_payload():
    evidence = [{"evidence_id": "EV-001", "claim": "A supported claim", "source_title": "Primary source",
                "source_uri": "https://example.org/source", "accessed_at": "2026-12-20T10:00:00Z"}]
    return {
        "topic_research": evidence, "context_research": [{**evidence[0], "evidence_id": "EV-002"}],
        "fact_checks": [{"claim": "A supported claim", "evidence_id": "EV-001", "result": "confirmed", "checked_by": "researcher"}],
        "audience_research": {"audience": "children 6-9", "method": "reviewed brief"},
        "comparable_works": [{**evidence[0], "evidence_id": "EV-003"}],
        "project_analysis": [{**evidence[0], "evidence_id": "EV-004"}],
        "trend_analysis": [{**evidence[0], "evidence_id": "EV-005"}],
        "technology_analysis": [{**evidence[0], "evidence_id": "EV-006"}],
        "visual_references": [{"title": "Reference image", "source_uri": "https://example.org/img", "creator_or_owner": "Artist", "rights_status": "original"}],
        "audio_references": [{"title": "Sound reference", "source_uri": "https://example.org/audio", "creator_or_owner": "Composer", "rights_status": "public_domain"}],
        "motion_research": [{**evidence[0], "evidence_id": "EV-007"}],
        "anatomy_biomechanics": {"applicability": "not_applicable", "reason": "No anatomically complex action"},
        "physical_processes": [{**evidence[0], "evidence_id": "EV-008"}],
        "research_base": {"index": "research/index.json", "evidence_count": 8},
        "copyright_reviews": [{"asset_id": "REF-01", "source_uri": "https://example.org/img", "rights_status": "original", "reviewer": "reviewer", "decision_id": "RIGHTS-01"}],
        "license_reviews": [{"asset_id": "REF-02", "source_uri": "https://example.org/audio", "rights_status": "public_domain", "reviewer": "reviewer", "decision_id": "RIGHTS-02"}],
        "reference_library": [{"title": "Reference image", "source_uri": "https://example.org/img", "creator_or_owner": "Artist", "rights_status": "original"}],
        "claims_register": [{"claim": "A supported claim", "status": "verified", "evidence_ids": ["EV-001"]}],
        "package_metadata": {"package_id": "RESEARCH-001", "owner": "WP01", "version": "1.0.0"},
        "handoff": {"recipient": "WP01 concept development", "manifest": "research/manifest.json"},
    }


class Stage02ResearchPackageTests(unittest.TestCase):
    def test_complete_research_requires_human_handoff(self):
        result = build_research_package(valid_payload(), charter_sha256="a" * 64)
        self.assertEqual(result["status"], "HUMAN_HANDOFF_REQUIRED")
        self.assertEqual(result["validation_issues"], [])
        self.assertEqual(len(result["sha256"]), 64)

    def test_handoff_requires_named_approver_and_decision(self):
        approval = {"50": {"approved": True, "approver": "producer", "decision_id": "HANDOFF-50"}}
        result = build_research_package(valid_payload(), charter_sha256="a" * 64, approvals=approval)
        self.assertEqual(result["status"], "READY_FOR_CREATIVE_DEVELOPMENT")

    def test_unresolved_rights_block_handoff(self):
        payload = valid_payload()
        payload["license_reviews"][0]["rights_status"] = "permission_required"
        approval = {"50": {"approved": True, "approver": "producer", "decision_id": "HANDOFF-50"}}
        result = build_research_package(payload, charter_sha256="a" * 64, approvals=approval)
        self.assertEqual(result["status"], "RIGHTS_REVIEW_REQUIRED")
        self.assertEqual(result["pending_rights_review"], ["REF-02"])

    def test_missing_source_and_invalid_upstream_are_reported(self):
        payload = valid_payload()
        del payload["fact_checks"]
        issues = validate_research_inputs(payload)
        self.assertTrue(any(issue.source_number == 33 and issue.code == "MISSING" for issue in issues))
        result = build_research_package(payload, charter_sha256="bad")
        self.assertEqual(result["status"], "NEEDS_INPUT")

    def test_duplicate_evidence_ids_are_rejected(self):
        payload = valid_payload()
        payload["context_research"][0]["evidence_id"] = "EV-001"
        issues = validate_research_inputs(payload)
        self.assertTrue(any(issue.code == "DUPLICATE_EVIDENCE_ID" for issue in issues))


if __name__ == "__main__":
    unittest.main()
