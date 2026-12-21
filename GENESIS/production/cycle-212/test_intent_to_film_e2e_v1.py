#!/usr/bin/env python3
"""End-to-end tests: ONE INTENT -> ONE FILM closed loop (synthetic media).

This is the main integration contract of GENESIS per the current stage
report: no manual data passes between stages, every object carries lineage
to the single intent, independent QA can reject, and the release package
resolves only after QA PASS.
"""
from __future__ import annotations
import copy, importlib.util, json, sys, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("asset_contract_v1", Path(__file__).with_name("asset_contract_v1.py"))
_ac = importlib.util.module_from_spec(_spec); sys.modules["asset_contract_v1"] = _ac; _spec.loader.exec_module(_ac)
_spec2 = importlib.util.spec_from_file_location("intent_to_film_e2e_v1", Path(__file__).with_name("intent_to_film_e2e_v1.py"))
e2e = importlib.util.module_from_spec(_spec2); sys.modules["intent_to_film_e2e_v1"] = e2e; _spec2.loader.exec_module(e2e)


def intent(**kw):
    d = {
        "intent_id": "INTENT-E2E-001",
        "project_id": "GENESIS-E2E-PILOT",
        "intent_text": "An unusual short animated film about friendship discovered through conflict",
        "creative_requirements": ["friendship revealed through conflict, not dialogue", "single visual metaphor"],
        "constraints": ["world rules must stay consistent", "no copyrighted characters"],
        "release_criteria": ["master decodes", "QA PASS", "provenance complete"],
        "authority": {"name": "producer-01", "role": "production_authority"},
    }
    d.update(kw); return d


def run(**kw):
    return e2e.run_intent_to_film(intent(**kw))


class IntentToFilmTests(unittest.TestCase):
    def test_happy_path_releases_package(self):
        r = run()
        self.assertEqual(r["gate"]["status"], "RELEASED")
        self.assertEqual(r["qa"]["status"], "PASS")
        self.assertTrue(all(c["ok"] for c in r["qa"]["checks"]))
        pkg = r["gate"]["release_package"]
        self.assertEqual(pkg["asset_type"], "release_package")
        self.assertEqual(pkg["qa_status"], "PASSED")
        types = [a["asset_type"] for a in r["assets"]]
        for expected in ("intent", "project_charter", "creative_plan", "story", "breakdown", "edit_decision_list", "master_manifest", "qa_report"):
            self.assertIn(expected, types)

    def test_single_intent_root_and_full_lineage(self):
        r = run()
        self.assertEqual(sum(1 for a in r["assets"] if a["asset_type"] == "intent"), 1)
        roots = [a["asset_id"] for a in r["assets"] if not a["inputs"]]
        self.assertEqual(roots, ["intent"])
        for a in r["assets"]:
            if a["asset_id"] != "intent":
                self.assertTrue(a["inputs"], f"{a['asset_id']} must reference its producers' inputs")

    def test_no_manual_data_passing(self):
        r = run()
        by_id = {a["asset_id"]: a for a in r["assets"]}
        self.assertEqual(by_id["charter"]["content"]["creative_requirements"], intent()["creative_requirements"])
        self.assertEqual(by_id["edl"]["content"]["order"], by_id["master_manifest"]["content"]["concat_order"])
        self.assertEqual(by_id["breakdown"]["content"]["counts"]["shots"], len(by_id["edl"]["content"]["order"]))

    def test_rerun_is_deterministic_no_duplicate_masters(self):
        r1, r2 = run(), run()
        self.assertEqual(r1["chain_digest"], r2["chain_digest"])
        self.assertEqual(sum(1 for a in r2["assets"] if a["asset_type"] == "master_manifest"), 1)

    def test_qa_rejects_tampered_edl_and_gate_blocks(self):
        r = run()
        assets = copy.deepcopy(r["assets"])
        edl = next(a for a in assets if a["asset_type"] == "edit_decision_list")
        shots = [s["shot_id"] for s in next(a for a in assets if a["asset_type"] == "breakdown")["content"]["shots"]]
        edl["content"]["order"] = list(reversed(shots))
        edl["content_digest"] = _ac.compute_digest(edl["content"])
        qa = e2e.independent_qa(assets, intent())
        self.assertEqual(qa["status"], "FAIL")
        gate = e2e.finalize(assets, qa)
        self.assertEqual(gate["status"], "BLOCKED")
        self.assertIsNone(gate["release_package"])
        self.assertTrue(gate["reasons"])

    def test_qa_rejects_broken_media_lineage(self):
        r = run()
        assets = copy.deepcopy(r["assets"])
        media = next(a for a in assets if a["asset_type"] == "media_video")
        media["evidence"][0]["sha256"] = "b" * 64
        qa = e2e.independent_qa(assets, intent())
        self.assertEqual(qa["status"], "FAIL")

    def test_failed_shot_blocks_release(self):
        r = run()
        assets = copy.deepcopy(r["assets"])
        media = next(a for a in assets if a["asset_type"] == "media_video")
        media["execution_status"] = "FAILED"
        media["qa_status"] = "PENDING"
        qa = e2e.independent_qa(assets, intent())
        self.assertEqual(qa["status"], "FAIL")
        self.assertEqual(e2e.finalize(assets, qa)["status"], "BLOCKED")

    def test_intent_needs_input(self):
        with self.assertRaises(ValueError): run(intent_text="  ")
        with self.assertRaises(ValueError): run(authority={"name": "  "})

    def test_media_is_labeled_synthetic(self):
        r = run()
        media = [a for a in r["assets"] if a["asset_type"] == "media_video"]
        self.assertTrue(media)
        for a in media:
            self.assertEqual(a["content"]["media_kind"], "synthetic_video")
            self.assertEqual(a["content"]["media_label"], e2e.MEDIA_LABEL)
        self.assertIn("SYNTHETIC", next(a for a in r["assets"] if a["asset_type"] == "master_manifest")["content"]["honesty_note"])


if __name__ == "__main__":
    unittest.main()
