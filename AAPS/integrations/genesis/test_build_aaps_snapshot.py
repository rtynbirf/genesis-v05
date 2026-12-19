import json
import tempfile
import unittest
from pathlib import Path

from build_aaps_snapshot import build_snapshot


class SnapshotIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.base = self.root / "GENESIS" / "production" / "apo-chemu"
        self.base.mkdir(parents=True)
        (self.base / "proof.md").write_text("source proof\n", encoding="utf-8")
        self.manifest = self.base / "PRODUCTION_PIPELINE.json"
        gates = {
            f"G{i}": {
                "status": "PASS" if i == 0 else "NOT_STARTED",
                "evidence": ["proof.md"] if i == 0 else [],
                "signoff": None,
            }
            for i in range(8)
        }
        self.manifest.write_text(json.dumps({
            "schema": "genesis-production-pipeline",
            "version": "test",
            "products": {"ep001": {"title": "Pilot", "gates": gates}},
        }), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_builds_joined_read_only_snapshot(self):
        result = build_snapshot(self.manifest, self.root, source_ref="test-sha")
        self.assertEqual(result["schema"], "aaps.genesis-integration-snapshot")
        self.assertEqual(result["derived_summary"]["products"], 1)
        self.assertEqual(result["derived_summary"]["gate_records"], 8)
        self.assertEqual(result["derived_summary"]["evidence_references"], 1)
        self.assertEqual(result["derived_summary"]["missing_or_empty_evidence"], 0)
        self.assertTrue(result["authority"]["human_signoff_not_inferred"])
        self.assertEqual(result["decision_proposals"]["overall_validation_status"], "NOT_PROVIDED")
        self.assertTrue(result["decision_proposals"]["policy"]["validation_is_not_approval"])
        self.assertIsNone(result["observation"]["products"][0]["gates"][0]["human_signoff"])

    def test_snapshot_observes_wtie_proposals_without_approving_them(self):
        proposal_dir = self.root / "GENESIS" / "production" / "apo-chemu"
        purpose = {
            "decision_state": "PROPOSAL_NOT_APPROVED",
            "purpose_domain": "EDUCATION",
            "learning_objectives_handoff": True,
            "objectives": [{
                "objective_id": "OBJ-1", "statement": "Support curiosity",
                "original_wording": "Support curiosity", "priority": "PRIMARY",
                "level": "AUDIENCE_EXPERIENCE", "evidence_type": "QUALITATIVE",
                "attribution": "CONTRIBUTORY", "success_criteria": "Qualitative review"
            }]
        }
        audience = {
            "decision_state": "PROPOSAL_NOT_APPROVED",
            "includes_children": False,
            "segments": [{
                "segment_id": "VIEWER-1", "role": "VIEWER", "priority": "PRIMARY",
                "priority_rationale": "Explicit proposal rationale",
                "confidence": "MEDIUM", "needs": ["clear explanation"],
                "motivations": ["curiosity"], "viewing_context": ["CO_VIEWING"],
                "barriers": [],
                "field_evidence": {
                    "needs": "SOURCED", "motivations": "SOURCED",
                    "viewing_context": "SOURCED", "barriers": "UNKNOWN"
                }
            }]
        }
        (proposal_dir / "PURPOSE_CHARTER_PROPOSAL.json").write_text(
            json.dumps(purpose), encoding="utf-8"
        )
        (proposal_dir / "AUDIENCE_PROFILE_PROPOSAL.json").write_text(
            json.dumps(audience), encoding="utf-8"
        )
        result = build_snapshot(self.manifest, self.root, source_ref="test-sha")
        proposals = result["decision_proposals"]
        self.assertEqual(proposals["overall_validation_status"], "READY_FOR_APPROVAL")
        self.assertEqual(proposals["purpose_charter"]["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertEqual(proposals["audience_profile"]["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertTrue(proposals["policy"]["validation_is_not_approval"])
        self.assertTrue(result["authority"]["aaps_does_not_approve_genesis_decisions"])
        self.assertEqual(result["schema_version"], "0.2.0")

    def test_current_project_proposals_are_observed_without_approval(self):
        from wtie_proposal_adapter import build_wtie_proposal_observation

        repository_root = Path(__file__).resolve().parents[3]
        result = build_wtie_proposal_observation(repository_root, source_ref="test-current-checkout")
        self.assertEqual(result["purpose_charter"]["status"], "PRESENT")
        self.assertEqual(result["purpose_charter"]["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertEqual(result["purpose_charter"]["validation_status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["audience_profile"]["status"], "PRESENT")
        self.assertEqual(result["audience_profile"]["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertEqual(result["audience_profile"]["research_authorization"], "NOT_GRANTED")
        self.assertEqual(result["audience_profile"]["validation_status"], "NEEDS_HUMAN_REVIEW")
        self.assertEqual(result["overall_validation_status"], "NEEDS_HUMAN_REVIEW")
        self.assertTrue(result["policy"]["research_authorization_not_inferred"])

    def test_rejects_manifest_outside_repository(self):
        with tempfile.TemporaryDirectory() as outside:
            foreign = Path(outside) / "pipeline.json"
            foreign.write_text(self.manifest.read_text(), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_snapshot(foreign, self.root, source_ref="test-sha")


if __name__ == "__main__":
    unittest.main()
