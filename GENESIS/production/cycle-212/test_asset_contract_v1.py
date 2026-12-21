#!/usr/bin/env python3
"""Contract tests for the GENESIS Unified Production Asset Contract v1."""
from __future__ import annotations
import importlib.util, sys, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("asset_contract_v1", Path(__file__).with_name("asset_contract_v1.py"))
ac = importlib.util.module_from_spec(_spec); sys.modules["asset_contract_v1"] = ac; _spec.loader.exec_module(ac)


def asset(**kw):
    a = ac.make_asset(
        asset_id="A-1", asset_type="story", intent_ref="INTENT-001",
        producer={"name": "worker-x", "version": "1.2"},
        content={"beats": ["setup", "turn", "resolution"]},
        inputs=["charter"], dependencies=["charter"],
        creative_requirements=["tone: warm"],
        evidence=[{"evidence_id": "E-1", "kind": "file", "sha256": "a" * 64, "reference": "story.json"}],
    )
    for key, value in kw.items():
        a[key] = value
    ac.validate_asset(a)
    return a


class MakeAssetTests(unittest.TestCase):
    def test_valid_asset_passes(self):
        a = asset()
        self.assertEqual(a["schema_version"], "1.0")
        self.assertEqual(len(a["content_digest"]), 64)
        self.assertEqual(a["qa_status"], "PENDING")

    def test_digest_deterministic(self):
        self.assertEqual(asset()["content_digest"], asset()["content_digest"])

    def test_digest_tracks_content(self):
        other = ac.make_asset(
            asset_id="A-1", asset_type="story", intent_ref="INTENT-001",
            producer={"name": "worker-x", "version": "1.2"},
            content={"beats": ["x"]},
        )
        self.assertNotEqual(other["content_digest"], asset()["content_digest"])


class ValidationTests(unittest.TestCase):
    def test_missing_field_rejected(self):
        a = asset(); del a["intent_ref"]
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_unknown_field_rejected(self):
        a = asset(); a["mystery"] = 1
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_unknown_asset_type_rejected(self):
        with self.assertRaises(ValueError): asset(asset_type="vibe")

    def test_unknown_execution_status_rejected(self):
        with self.assertRaises(ValueError): asset(execution_status="DONE")

    def test_unknown_acceptance_status_rejected(self):
        with self.assertRaises(ValueError): asset(qa_status="MAYBE")

    def test_failed_cannot_be_passed(self):
        with self.assertRaises(ValueError): asset(execution_status="FAILED", qa_status="PASSED")

    def test_bad_digest_rejected(self):
        a = asset(); a["content_digest"] = "Z" * 64
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_tampered_content_rejected(self):
        a = asset(); a["content"]["beats"] = ["broken"]
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_scalar_content_tampering_rejected(self):
        a = asset(); a["content"] = "tampered scalar"
        with self.assertRaisesRegex(ValueError, "content_digest does not match content"):
            ac.validate_asset(a)

    def test_missing_content_rejected(self):
        a = asset(); del a["content"]
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_chain_digest_rejects_tampered_content(self):
        a = asset(); a["content"] = "tampered scalar"
        with self.assertRaises(ValueError): ac.asset_chain_digest([a])

    def test_bad_evidence_digest_rejected(self):
        a = asset(); a["evidence"][0]["sha256"] = "nope"
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_duplicate_inputs_rejected(self):
        with self.assertRaises(ValueError): asset(inputs=["charter", "charter"])

    def test_bad_provenance_time_rejected(self):
        a = asset(); a["provenance"]["created_at_utc"] = "yesterday"
        with self.assertRaises(ValueError): ac.validate_asset(a)

    def test_impossible_provenance_calendar_date_rejected(self):
        a = asset(); a["provenance"]["created_at_utc"] = "2026-99-99T25:61:61Z"
        with self.assertRaisesRegex(ValueError, "invalid calendar date/time"):
            ac.validate_asset(a)


class AcceptanceStateTests(unittest.TestCase):
    def test_waived_requires_documented_waiver(self):
        with self.assertRaises(ValueError): asset(qa_status="WAIVED")
        waived = asset(qa_status="WAIVED", waiver={"reason": "externally certified by distributor", "authority": "producer-01"})
        ac.validate_asset(waived)

    def test_waiver_is_not_automatic_pass(self):
        a = asset(qa_status="WAIVED", waiver={"reason": "r", "authority": "producer-01"})
        self.assertNotEqual(a["qa_status"], "PASSED")


class LineageTests(unittest.TestCase):
    def test_chain_resolves(self):
        a1 = asset(inputs=[], dependencies=[])
        b = asset(); b["asset_id"] = "A-2"; b["inputs"] = ["A-1"]; b["dependencies"] = ["A-1"]
        ac.validate_lineage([a1, b])

    def test_dangling_reference_rejected(self):
        a = asset(); a["inputs"] = ["ghost"]
        with self.assertRaises(ValueError): ac.validate_lineage([a])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError): ac.validate_lineage([asset(), asset()])

    def test_chain_digest_order_independent(self):
        a1 = asset(); a2 = asset(); a2["asset_id"] = "A-2"
        self.assertEqual(ac.asset_chain_digest([a1, a2]), ac.asset_chain_digest([a2, a1]))


if __name__ == "__main__":
    unittest.main()
