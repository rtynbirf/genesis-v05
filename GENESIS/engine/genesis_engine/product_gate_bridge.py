# -*- coding: utf-8 -*-
"""Read-only bridge between product gates G0-G7 and the 1,585-operation engine.

This bridge observes both systems and reports alignment. It never writes an
approval, promotes operation state, or treats a declared PASS as human sign-off.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import pathlib
import re
from collections import Counter

from .core import SATISFYING

GATE_ORDER = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")

# Ranges are source-catalogue associations, not fabricated dependency edges.
# Cross-cutting IDs are supporting controls, not stage replacements.
PRODUCT_GATE_MAPPING = {
    "G0": {"source_ranges": [[31, 69]], "cross_cutting_ids": [], "catalog_gate_refs": [],
           "mapping_note": "Research and factual-source operations; no exact G01-G16 equivalent."},
    "G1": {"source_ranges": [], "cross_cutting_ids": [1567, 1571, 1574], "catalog_gate_refs": [],
           "mapping_note": "Safety is supported by QA, risk and approval systems; no exact G01-G16 equivalent."},
    "G2": {"source_ranges": [[70, 125]], "cross_cutting_ids": [1561, 1573, 1574], "catalog_gate_refs": ["G02"],
           "mapping_note": "Story and screenplay operations; G02 is the related catalogue approval."},
    "G3": {"source_ranges": [[150, 345]], "cross_cutting_ids": [1562, 1563, 1564, 1574], "catalog_gate_refs": ["G03", "G04", "G05"],
           "mapping_note": "Visual direction through storyboard; related visual/composition/storyboard approvals."},
    "G4": {"source_ranges": [[383, 424], [961, 1048]], "cross_cutting_ids": [1574, 1580], "catalog_gate_refs": ["G12"],
           "mapping_note": "Voice/sound preproduction and sound production/mastering."},
    "G5": {"source_ranges": [[317, 366]], "cross_cutting_ids": [1561, 1573, 1574], "catalog_gate_refs": ["G05"],
           "mapping_note": "Storyboard/animatic time-structure operations; overlaps G3 intentionally."},
    "G6": {"source_ranges": [[926, 960], [1049, 1276]], "cross_cutting_ids": [1567, 1568, 1584], "catalog_gate_refs": ["G13", "G14"],
           "mapping_note": "Image post-production/editing, subtitles, final assembly, QC, correction, acceptance and mastering."},
    "G7": {"source_ranges": [[1309, 1387], [1547, 1560]], "cross_cutting_ids": [1574, 1580, 1585], "catalog_gate_refs": ["G15", "G16"],
           "mapping_note": "Publication readiness/distribution/archive plus rights clearance."},
}


class ProductGateBridge:
    """Compare product-gate evidence/sign-off with mapped operation readiness."""

    def __init__(self, registry, gate_engine, rules_path: pathlib.Path | None = None):
        self.registry = registry
        self.gate_engine = gate_engine
        self.pipeline_path = pathlib.Path(gate_engine.pipeline_path)
        self.rules_path = pathlib.Path(rules_path) if rules_path else self.pipeline_path.parent / "AGENT_WORK_RULES.json"
        self._rules = None

    def _load_rules(self) -> dict:
        if self._rules is None:
            self._rules = json.loads(self.rules_path.read_text(encoding="utf-8"))
        return self._rules

    def _latest_review(self, product_id: str, gate_id: str) -> dict:
        rules = self._load_rules()
        key = f"{product_id}:{gate_id}"
        if key not in set(rules.get("review_required", [])):
            return {"status": "NOT_REQUIRED", "file": None}
        review_dir = self.pipeline_path.parent / "reviews"
        candidates = []
        pattern = re.compile(re.escape(product_id) + r"__" + re.escape(gate_id) + r"\.r(\d+)\.json$")
        if review_dir.is_dir():
            for path in review_dir.iterdir():
                match = pattern.fullmatch(path.name)
                if match:
                    candidates.append((int(match.group(1)), path))
        if not candidates:
            return {"status": "MISSING", "file": None}
        _, path = max(candidates, key=lambda row: row[0])
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"status": "INVALID", "file": path.name}
        allowed = set(rules.get("reviewers", {}).get(gate_id, []))
        reviewer = record.get("reviewer_role")
        checklist = record.get("checklist")
        checks_ok = isinstance(checklist, list) and bool(checklist) and all(
            isinstance(row, dict)
            and isinstance(row.get("item"), str) and bool(row["item"].strip())
            and str(row.get("result", "")).lower() in {"pass", "passed"}
            for row in checklist
        )
        review_date = record.get("date")
        date_ok = False
        if isinstance(review_date, str):
            try:
                date_ok = dt.date.fromisoformat(review_date).isoformat() == review_date
            except ValueError:
                date_ok = False
        findings = record.get("findings")
        valid = (
            record.get("product") == product_id
            and record.get("gate") == gate_id
            and reviewer in allowed
            and reviewer != rules.get("roles", {}).get(gate_id)
            and record.get("verdict") == "accepted"
            and date_ok
            and checks_ok
            and isinstance(findings, list) and not findings
        )
        return {"status": "ACCEPTED" if valid else "INVALID", "file": path.name,
                "reviewer_role": reviewer, "verdict": record.get("verdict")}

    def _mapped_operations(self, gate_id: str) -> list:
        mapping = PRODUCT_GATE_MAPPING[gate_id]
        numbers = set(mapping["cross_cutting_ids"])
        for first, last in mapping["source_ranges"]:
            numbers.update(range(first, last + 1))
        by_no = self.registry.ops_by_no()
        return [self.registry.get(by_no[number]) for number in sorted(numbers) if number in by_no]

    def inspect_product(self, product_id: str) -> dict:
        pipeline = self.gate_engine._load_pipeline()
        product = pipeline.get("products", {}).get(product_id)
        if product is None:
            raise KeyError(f"Unknown product: {product_id}")
        evidence_report = self.gate_engine.verify_product(product_id)
        evidence_by_gate = {row["gate"]: row for row in evidence_report["gates"]}
        rules = self._load_rules()
        result_gates = []
        previous_accepted = True

        for gate_id in GATE_ORDER:
            declared = product.get("gates", {}).get(gate_id)
            mapping = PRODUCT_GATE_MAPPING[gate_id]
            operations = self._mapped_operations(gate_id)
            status_counts = Counter(op.status for op in operations)
            blocking = [op.id for op in operations if op.status not in SATISFYING]
            related_catalog = {
                ref: self.gate_engine.catalog_gate_status(ref)
                for ref in mapping["catalog_gate_refs"]
            }
            if declared is None:
                result_gates.append({
                    "gate": gate_id,
                    "declared_status": "MISSING",
                    "evidence_status": "UNKNOWN",
                    "evidence_ok": False,
                    "signoff_present": False,
                    "signoff_status": "MISSING",
                    "review": {"status": "UNKNOWN", "file": None},
                    "acceptance_status": "MISSING_GATE",
                    "source_ranges": mapping["source_ranges"],
                    "cross_cutting_ids": mapping["cross_cutting_ids"],
                    "catalog_gate_refs": mapping["catalog_gate_refs"],
                    "mapping_note": mapping["mapping_note"],
                    "operation_count": len(operations),
                    "operation_status_counts": dict(sorted(status_counts.items())),
                    "blocking_operation_count": len(blocking),
                    "blocking_operation_sample": blocking[:20],
                    "related_catalog_gates": related_catalog,
                    "operations_aligned": False,
                    "alignment": "NOT_ALIGNED",
                })
                previous_accepted = False
                continue
            evidence_row = evidence_by_gate.get(gate_id, {})
            evidence_items = evidence_row.get("evidence", [])
            evidence_ok = bool(evidence_items) and all(item.get("ok") for item in evidence_items)
            signoff_value = declared.get("signoff")
            signoff_text = signoff_value.strip() if isinstance(signoff_value, str) else ""
            signoff_present = bool(signoff_text) and signoff_text.lower() not in {"pending", "tbd", "none", "null", "n/a", "unknown"}
            review = self._latest_review(product_id, gate_id)

            if declared.get("status") != "PASS":
                acceptance = declared.get("status", "UNKNOWN")
            elif not evidence_ok:
                acceptance = "EVIDENCE_MISSING"
            elif not signoff_present:
                acceptance = "HUMAN_APPROVAL_REQUIRED"
            elif review["status"] in {"MISSING", "INVALID"}:
                acceptance = "REVIEW_REQUIRED"
            elif not previous_accepted:
                acceptance = "BLOCKED_UPSTREAM"
            else:
                acceptance = "ACCEPTED"

            previous_accepted = acceptance == "ACCEPTED"
            operations_aligned = bool(operations) and not blocking
            result_gates.append({
                "gate": gate_id,
                "declared_status": declared.get("status"),
                "evidence_status": evidence_row.get("proved", "UNKNOWN"),
                "evidence_ok": evidence_ok,
                "signoff_present": signoff_present,
                "signoff_status": "RECORDED" if signoff_present else "MISSING_OR_PLACEHOLDER",
                "review": review,
                "acceptance_status": acceptance,
                "source_ranges": mapping["source_ranges"],
                "cross_cutting_ids": mapping["cross_cutting_ids"],
                "catalog_gate_refs": mapping["catalog_gate_refs"],
                "mapping_note": mapping["mapping_note"],
                "operation_count": len(operations),
                "operation_status_counts": dict(sorted(status_counts.items())),
                "blocking_operation_count": len(blocking),
                "blocking_operation_sample": blocking[:20],
                "related_catalog_gates": related_catalog,
                "operations_aligned": operations_aligned,
                "alignment": "ALIGNED" if acceptance == "ACCEPTED" and operations_aligned else (
                    "PRODUCT_GATE_ONLY" if acceptance == "ACCEPTED" else "NOT_ALIGNED"
                ),
            })

        snapshot = {
            "schema": "genesis-product-gate-bridge",
            "version": "1.1.0",
            "product": product_id,
            "title": product.get("title", ""),
            "pipeline_version": pipeline.get("version"),
            "source_registry": "GENESIS/production/full-cycle-1585/full_cycle_registry_1585.json",
            "gates": result_gates,
        }
        canonical = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        snapshot["snapshot_sha256"] = hashlib.sha256(canonical).hexdigest()
        snapshot["accepted_gate_count"] = sum(row["acceptance_status"] == "ACCEPTED" for row in result_gates)
        snapshot["aligned_gate_count"] = sum(row["alignment"] == "ALIGNED" for row in result_gates)
        snapshot["ready_for_next_gate"] = bool(result_gates) and all(
            row["acceptance_status"] == "ACCEPTED" and row["operations_aligned"]
            for row in result_gates
        )
        return snapshot

    def inspect_all(self) -> dict:
        pipeline = self.gate_engine._load_pipeline()
        products = [self.inspect_product(product_id) for product_id in sorted(pipeline.get("products", {}))]
        return {
            "schema": "genesis-product-gate-bridge-report",
            "version": "1.1.0",
            "pipeline_version": pipeline.get("version"),
            "products": products,
            "accepted_gates": sum(row["accepted_gate_count"] for row in products),
            "aligned_gates": sum(row["aligned_gate_count"] for row in products),
        }
