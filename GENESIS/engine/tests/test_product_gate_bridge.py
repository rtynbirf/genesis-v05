import json
import tempfile
import unittest
from pathlib import Path

from genesis_engine.product_gate_bridge import ProductGateBridge


class FakeOperation:
    def __init__(self, number, status):
        self.id = f"OPS-{number:05d}"
        self.global_no = number
        self.status = status


class FakeRegistry:
    def __init__(self, status="APPROVED"):
        self._ops = {f"OPS-{number:05d}": FakeOperation(number, status) for number in range(1, 1586)}
        self._by_no = {number: f"OPS-{number:05d}" for number in range(1, 1586)}

    def ops_by_no(self):
        return self._by_no

    def get(self, op_id):
        return self._ops[op_id]


class FakeGateEngine:
    def __init__(self, pipeline_path, pipeline, evidence_ok=True):
        self.pipeline_path = Path(pipeline_path)
        self.pipeline = pipeline
        self.evidence_ok = evidence_ok

    def _load_pipeline(self):
        return self.pipeline

    def verify_product(self, product_id):
        product = self.pipeline["products"][product_id]
        rows = []
        for gate_id, gate in product["gates"].items():
            rows.append({
                "gate": gate_id,
                "proved": "PASS" if self.evidence_ok else "EVIDENCE_MISSING",
                "evidence": [{"file": "fixture.md", "ok": self.evidence_ok}],
            })
        return {"gates": rows}

    def catalog_gate_status(self, gate_id):
        return {"id": gate_id, "verdict": "PASS"}


def make_product(gates=("G0", "G1", "G2", "G3", "G4"), signoff=True):
    return {
        "title": "Fixture product",
        "gates": {
            gate_id: {
                "status": "PASS",
                "signoff": "authorized human record" if signoff else None,
                "evidence": ["fixture.md"],
            }
            for gate_id in gates
        },
    }


class ProductGateBridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pipeline_path = self.root / "PRODUCTION_PIPELINE.json"
        self.rules_path = self.root / "AGENT_WORK_RULES.json"
        self.rules = {
            "review_required": ["apo-chemu-001:G4"],
            "reviewers": {"G4": ["science_editor"]},
        }
        self.rules_path.write_text(json.dumps(self.rules), encoding="utf-8")
        self.pipeline = {
            "version": "test",
            "products": {"apo-chemu-001": make_product()},
        }
        self.pipeline_path.write_text(json.dumps(self.pipeline), encoding="utf-8")

    def bridge(self, operation_status="APPROVED", evidence_ok=True):
        gate_engine = FakeGateEngine(self.pipeline_path, self.pipeline, evidence_ok=evidence_ok)
        return ProductGateBridge(FakeRegistry(operation_status), gate_engine, self.rules_path)

    def write_review(self, checklist=None, date="2026-12-20"):
        review_dir = self.root / "reviews"
        review_dir.mkdir(exist_ok=True)
        record = {
            "product": "apo-chemu-001",
            "gate": "G4",
            "reviewer_role": "science_editor",
            "verdict": "accepted",
            "date": date,
            "checklist": checklist if checklist is not None else [{"item": "mix checked", "result": "pass"}],
            "findings": [],
        }
        (review_dir / "apo-chemu-001__G4.r1.json").write_text(json.dumps(record), encoding="utf-8")

    def test_required_review_and_signoff_unlock_only_after_upstream(self):
        self.write_review()
        report = self.bridge().inspect_product("apo-chemu-001")
        gate4 = next(row for row in report["gates"] if row["gate"] == "G4")
        self.assertEqual(gate4["acceptance_status"], "ACCEPTED")
        self.assertEqual(gate4["alignment"], "ALIGNED")
        self.assertEqual(gate4["catalog_gate_refs"], ["G12"])

    def test_missing_signoff_fails_closed_and_blocks_descendants(self):
        self.pipeline["products"]["apo-chemu-001"] = make_product(signoff=True)
        self.pipeline["products"]["apo-chemu-001"]["gates"]["G0"]["signoff"] = None
        report = self.bridge().inspect_product("apo-chemu-001")
        by_gate = {row["gate"]: row for row in report["gates"]}
        self.assertEqual(by_gate["G0"]["acceptance_status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(by_gate["G1"]["acceptance_status"], "BLOCKED_UPSTREAM")

    def test_placeholder_signoff_is_not_accepted(self):
        self.pipeline["products"]["apo-chemu-001"]["gates"]["G0"]["signoff"] = "TBD"
        report = self.bridge().inspect_product("apo-chemu-001")
        self.assertEqual(report["gates"][0]["acceptance_status"], "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(report["gates"][0]["signoff_status"], "MISSING_OR_PLACEHOLDER")
    def test_missing_evidence_fails_closed_even_when_declared_pass(self):
        report = self.bridge(evidence_ok=False).inspect_product("apo-chemu-001")
        self.assertEqual(report["gates"][0]["acceptance_status"], "EVIDENCE_MISSING")

    def test_missing_required_review_fails_closed(self):
        report = self.bridge().inspect_product("apo-chemu-001")
        gate4 = next(row for row in report["gates"] if row["gate"] == "G4")
        self.assertEqual(gate4["acceptance_status"], "REVIEW_REQUIRED")

    def test_unaccepted_operations_prevent_gate_alignment(self):
        report = self.bridge(operation_status="NOT_STARTED").inspect_product("apo-chemu-001")
        gate0 = report["gates"][0]
        self.assertEqual(gate0["acceptance_status"], "ACCEPTED")
        self.assertFalse(gate0["operations_aligned"])
        self.assertEqual(gate0["alignment"], "NOT_ALIGNED")

    def test_impossible_calendar_date_invalidates_review(self):
        self.write_review(date="2026-02-30")
        report = self.bridge().inspect_product("apo-chemu-001")
        gate4 = next(row for row in report["gates"] if row["gate"] == "G4")
        self.assertEqual(gate4["review"]["status"], "INVALID")
        self.assertEqual(gate4["acceptance_status"], "REVIEW_REQUIRED")
    def test_empty_review_checklist_is_invalid(self):
        self.write_review(checklist=[])
        report = self.bridge().inspect_product("apo-chemu-001")
        gate4 = next(row for row in report["gates"] if row["gate"] == "G4")
        self.assertEqual(gate4["review"]["status"], "INVALID")
        self.assertEqual(gate4["acceptance_status"], "REVIEW_REQUIRED")

    def test_missing_gate_is_reported_and_blocks_downstream(self):
        del self.pipeline["products"]["apo-chemu-001"]["gates"]["G2"]
        report = self.bridge().inspect_product("apo-chemu-001")
        by_gate = {row["gate"]: row for row in report["gates"]}
        self.assertEqual(by_gate["G2"]["acceptance_status"], "MISSING_GATE")
        self.assertEqual(by_gate["G3"]["acceptance_status"], "BLOCKED_UPSTREAM")
    def test_source_ranges_match_canonical_stage_boundaries(self):
        report = self.bridge().inspect_product("apo-chemu-001")
        by_gate = {row["gate"]: row for row in report["gates"]}
        self.assertEqual(by_gate["G0"]["source_ranges"], [[31, 69]])
        self.assertEqual(by_gate["G5"]["source_ranges"], [[317, 366]])
        self.assertEqual(by_gate["G6"]["source_ranges"], [[926, 960], [1049, 1276]])
    def test_mapping_does_not_invent_catalog_gate_equivalents(self):
        report = self.bridge().inspect_product("apo-chemu-001")
        by_gate = {row["gate"]: row for row in report["gates"]}
        self.assertEqual(by_gate["G0"]["catalog_gate_refs"], [])
        self.assertEqual(by_gate["G1"]["catalog_gate_refs"], [])
        self.assertEqual(by_gate["G1"]["cross_cutting_ids"], [1567, 1571, 1574])


if __name__ == "__main__":
    unittest.main()
