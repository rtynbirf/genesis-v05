import json
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE_PATH = ROOT / "work_type_intelligence_engine.py"
SPEC = importlib.util.spec_from_file_location("genesis_root_wtie", ENGINE_PATH)
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)
work_type_intelligence_engine = ENGINE.work_type_intelligence_engine
impact_analysis = ENGINE.impact_analysis
approve_profile = ENGINE.approve_profile
WTIEError = ENGINE.WTIEError

PROFILE = ROOT / "GENESIS" / "production" / "apo-chemu" / "WORK_TYPE_PROFILE.json"


class TestWTIEProductionProfile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(PROFILE.read_text(encoding="utf-8"))
        cls.result = work_type_intelligence_engine(
            cls.payload["brief"], cls.payload["evidence"]
        )

    def test_real_project_profile_matches_expected_classification(self):
        self.assertEqual(self.result["classification"], self.payload["expected_classification"])

    def test_apo_chemu_routes_to_series_and_learning_branches(self):
        branches = {item["branch"] for item in self.result["production_branches"]}
        self.assertIn("series_continuity", branches)
        self.assertIn("learning_design", branches)
        self.assertIn("deliverable_packaging", branches)

    def test_unknown_medium_is_not_guessed(self):
        self.assertEqual(self.result["classification"]["medium"], ["UNKNOWN"])
        self.assertIn("technical_delivery_unresolved",
                      {item["branch"] for item in self.result["production_branches"]})

    def test_live_profile_remains_proposal_not_approval(self):
        self.assertEqual(self.payload["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertNotEqual(self.result["status"], "APPROVED")

    def test_all_declared_evidence_sources_exist(self):
        for dimension, records in self.payload["evidence"].items():
            for record in records:
                source = ROOT / record["source"]
                self.assertTrue(source.is_file(), f"missing evidence source for {dimension}: {record['source']}")

    def test_profile_keeps_unproven_medium_unknown(self):
        self.assertEqual(self.payload["brief"]["medium"], "UNKNOWN")
        self.assertEqual(self.payload["confidence"]["medium"], 0)

    def test_impact_analysis_preserves_both_snapshots(self):
        before = json.loads(json.dumps(self.result))
        proposed = json.loads(json.dumps(self.result))
        proposed["classification"]["distribution"] = ["STREAMING"]
        impact = impact_analysis(before, proposed)
        self.assertEqual(impact["changed_dimensions"], ["distribution"])
        self.assertTrue(impact["approval_required"])
        self.assertFalse(impact["history_mutated"])
        self.assertEqual(before["classification"]["distribution"], ["WEB"])


    def test_wtie_branches_cover_real_production_graph_without_mutating_gates(self):
        pipeline_path = ROOT / "GENESIS" / "production" / "apo-chemu" / "PRODUCTION_PIPELINE.json"
        pipeline = json.loads(pipeline_path.read_text(encoding="utf-8"))
        before = json.loads(json.dumps(pipeline["products"]))
        branches = {item["branch"] for item in self.result["production_branches"]}

        self.assertTrue(pipeline["products"])
        self.assertIn("series_continuity", branches)
        self.assertIn("learning_design", branches)
        self.assertIn("deliverable_packaging", branches)

        # WTIE proposes routing requirements; it never edits gate status or sign-off.
        self.assertEqual(pipeline["products"], before)
        for product in pipeline["products"].values():
            self.assertEqual(set(product["gates"]), {f"G{i}" for i in range(8)})
            self.assertTrue(all("status" in gate and "signoff" in gate
                                for gate in product["gates"].values()))


    def test_wtie_branches_resolve_to_real_production_evidence(self):
        production_root = ROOT / "GENESIS" / "production" / "apo-chemu"
        mapping_path = production_root / "WTIE_PRODUCTION_BRANCH_MAP.json"
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
        generated = {item["branch"] for item in self.result["production_branches"]}

        for branch in ("series_continuity", "learning_design", "deliverable_packaging"):
            self.assertIn(branch, generated)
            self.assertEqual(mapping["branches"][branch]["evidence_status"], "EXISTS")
            self.assertTrue(mapping["branches"][branch]["source_artifacts"])
            for relpath in mapping["branches"][branch]["source_artifacts"]:
                artifact = production_root / relpath
                self.assertTrue(artifact.is_file(), f"{branch}: missing mapped evidence {relpath}")

        # Classification uncertainty and decision authority remain explicit.
        self.assertEqual(mapping["unresolved_dimensions"]["medium"], "UNKNOWN")
        self.assertEqual(mapping["unresolved_dimensions"]["approval"], "PROPOSAL_NOT_APPROVED")


    def test_engine_branch_contract_matches_concrete_project_evidence(self):
        production_root = ROOT / "GENESIS" / "production" / "apo-chemu"
        mapping = json.loads((production_root / "WTIE_PRODUCTION_BRANCH_MAP.json").read_text(encoding="utf-8"))
        branches = {item["branch"]: item for item in self.result["production_branches"]}

        for branch in ("series_continuity", "learning_design", "deliverable_packaging"):
            contract = mapping["branches"][branch]
            self.assertIn(branch, branches)
            self.assertEqual(
                branches[branch].get("artifacts", []),
                contract["engine_required_artifacts"],
                f"WTIE abstract artifact contract drifted for {branch}",
            )
            for relpath in contract["source_artifacts"]:
                self.assertTrue((production_root / relpath).is_file(), f"missing concrete evidence: {relpath}")

        self.assertEqual(
            branches["deliverable_packaging"]["deliverables"],
            mapping["branches"]["deliverable_packaging"]["engine_deliverable_values"],
        )


    def test_canonical_engine_keeps_work_form_purpose_medium_and_delivery_orthogonal(self):
        proposal = work_type_intelligence_engine({
            "work_form": "SHORT_FILM",
            "purpose": ["EDUCATION", "ENTERTAINMENT"],
            "narrative": "LINEAR",
            "medium": "UNKNOWN",
            "distribution": ["WEB", "STREAMING"],
            "deliverables": ["MAIN_RELEASE", "ACCESSIBILITY_VERSION"],
        })
        self.assertEqual(proposal["classification"]["work_form"], ["SHORT_FILM"])
        self.assertEqual(proposal["classification"]["purpose"], ["EDUCATION", "ENTERTAINMENT"])
        self.assertEqual(proposal["classification"]["medium"], ["UNKNOWN"])
        self.assertEqual(proposal["classification"]["distribution"], ["WEB", "STREAMING"])
        self.assertEqual(proposal["classification"]["deliverables"], ["MAIN_RELEASE", "ACCESSIBILITY_VERSION"])
        self.assertNotEqual(proposal["status"], "APPROVED")

    def test_multiple_primary_work_forms_are_flagged_not_silently_resolved(self):
        proposal = work_type_intelligence_engine({
            "work_form": ["SHORT_FILM", "SERIES"],
            "purpose": "ENTERTAINMENT",
            "narrative": "EPISODIC",
        })
        self.assertIn("MULTIPLE_PRIMARY_WORK_FORMS", {item["code"] for item in proposal["conflicts"]})
        self.assertEqual(proposal["status"], "NEEDS_HUMAN_REVIEW")

    def test_invalid_dimension_value_is_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "SHORT_FILM",
                "purpose": "ENTERTAINMENT",
                "narrative": "LINEAR",
                "medium": "MAGIC",
            })

    def test_approval_envelope_does_not_mutate_proposal(self):
        proposal = work_type_intelligence_engine({
            "work_form": "SHORT_FILM",
            "purpose": "ENTERTAINMENT",
            "narrative": "LINEAR",
        })
        before = json.loads(json.dumps(proposal))
        approved = approve_profile(proposal, "test-authority", "TEST-DECISION-001")
        self.assertEqual(proposal, before)
        self.assertEqual(approved["status"], "APPROVED")
        self.assertEqual(approved["decision"]["decision_id"], "TEST-DECISION-001")

    def test_conflicted_proposal_cannot_be_approved(self):
        proposal = work_type_intelligence_engine({
            "work_form": ["SHORT_FILM", "SERIES"],
            "purpose": "ENTERTAINMENT",
            "narrative": "EPISODIC",
        })
        with self.assertRaises(WTIEError):
            approve_profile(proposal, "test-authority", "TEST-DECISION-002")


    def test_positive_confidence_requires_dimension_specific_evidence(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "SHORT_FILM",
                "purpose": "ENTERTAINMENT",
                "narrative": "LINEAR",
                "confidence": {"work_form": 0.9},
            })

    def test_forged_ready_status_cannot_bypass_conflicts_or_unknowns(self):
        forged = {
            "schema": ENGINE.SCHEMA,
            "status": "READY_FOR_APPROVAL",
            "conflicts": [{"code": "FORGED_CONFLICT"}],
            "critical_unknowns": [],
        }
        with self.assertRaises(WTIEError):
            approve_profile(forged, "test-authority", "TEST-DECISION-003")

    def test_approval_requires_canonical_proposal_schema(self):
        with self.assertRaises(WTIEError):
            approve_profile({"status": "READY_FOR_APPROVAL"}, "test-authority", "TEST-DECISION-004")


    def test_set_inputs_are_normalized_deterministically(self):
        first = work_type_intelligence_engine({
            "work_form": "SHORT_FILM",
            "purpose": {"ENTERTAINMENT", "EDUCATION"},
            "narrative": "LINEAR",
        })
        second = work_type_intelligence_engine({
            "work_form": "SHORT_FILM",
            "purpose": {"EDUCATION", "ENTERTAINMENT"},
            "narrative": "LINEAR",
        })
        self.assertEqual(first["classification"], second["classification"])
        self.assertEqual(first["classification"]["purpose"], ["EDUCATION", "ENTERTAINMENT"])

    def test_boolean_confidence_is_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "SHORT_FILM",
                "purpose": "ENTERTAINMENT",
                "narrative": "LINEAR",
                "confidence": {"work_form": True},
            })

    def test_forged_approval_with_incomplete_classification_is_rejected(self):
        forged = {
            "schema": ENGINE.SCHEMA,
            "status": "READY_FOR_APPROVAL",
            "conflicts": [],
            "critical_unknowns": [],
            "classification": {"work_form": ["SHORT_FILM"]},
            "evidence": {},
            "confidence": {},
        }
        with self.assertRaises(WTIEError):
            approve_profile(forged, "test-authority", "TEST-DECISION-005")


    def test_approval_recomputes_derived_fields_instead_of_trusting_status(self):
        forged = work_type_intelligence_engine({
            "work_form": ["SHORT_FILM", "SERIES"],
            "purpose": "ENTERTAINMENT",
            "narrative": "EPISODIC",
        })
        forged["status"] = "READY_FOR_APPROVAL"
        forged["conflicts"] = []
        forged["critical_unknowns"] = []
        with self.assertRaises(WTIEError):
            approve_profile(forged, "test-authority", "TEST-DECISION-006")


if __name__ == "__main__":
    unittest.main()
