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


if __name__ == "__main__":
    unittest.main()
