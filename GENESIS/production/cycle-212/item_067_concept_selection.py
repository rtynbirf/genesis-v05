#!/usr/bin/env python3
"""GEN-PROD-067: record and verify the selection of the main concept.

Source title (verbatim): «Выбор основной концепции.»

An authorized decision-maker selects one variant; this module verifies that
the decision is consistent with the published evidence before it is
recorded:

- the selected variant must lie on the Pareto front of GEN-PROD-061
  (a dominated or vetoed variant can never be selected, even by an
  authority);
- every mandatory gate (062-065) must be PASS;
- the conditional gate 066 must be PASS when a series is planned, or
  WAIVED with a documented reason when it is not;
- all upstream SHA-256 bindings must match exactly;
- the variants package must exhibit MEASURABLE diversity: per Doshi &
  Hauser (Science Advances, 2024) generative AI improves individual ideas
  yet collapses collective diversity, so near-duplicate variants are
  rejected before selection. The guard is deliberately conservative: at
  least two distinct central conflicts and protagonists among the
  variants, and no pairwise logline similarity above 0.8 (Jaccard on
  word sets). Mitigation practice for homogenization (diverse creative
  personas; alternative non-conflict structure families such as
  kishōtenketsu) belongs upstream in GEN-PROD-060, not here.

The module itself never chooses between non-dominated alternatives: with
several front candidates the decision stays with the named authority,
which under the owner mandate (РШ-028/РШ-029) is the polymath agent
deciding by criteria fixed in advance; the selection record documents the
authority role verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

SOURCE_ID = 67
SOURCE_TITLE = "Выбор основной концепции."
ALGORITHM_VERSION = "1.1.0"
MANDATORY_GATES = ("GEN-PROD-062", "GEN-PROD-063", "GEN-PROD-064", "GEN-PROD-065")
CONDITIONAL_GATE = "GEN-PROD-066"
MAX_LOGLINE_SIMILARITY = 0.8
MIN_DISTINCT_CONFLICTS = 2
MIN_DISTINCT_PROTAGONISTS = 2
INPUT_FIELDS = {
    "variants_package",
    "variants_package_sha256",
    "comparison_result",
    "comparison_sha256",
    "gate_results",
    "selected_variant_id",
    "decision_rationale",
    "decided_by",
    "authority_role",
    "decided_on",
}


def _req(value: object, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: non-empty string required")
    return value.strip()


def _sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_upstream(data: dict) -> dict:
    package = data["variants_package"]
    if not isinstance(package, dict) or package.get("item_id") != "GEN-PROD-060":
        raise ValueError("upstream must be a GEN-PROD-060 Concept Variants Package")
    if package.get("approval_status") != "NOT_APPROVED":
        raise ValueError("upstream package must not be pre-approved")
    if data["variants_package_sha256"] != package.get("variants_sha256"):
        raise ValueError("variants_package_sha256 does not bind the supplied package")
    return package


def _validate_comparison(data: dict) -> dict:
    comparison = data["comparison_result"]
    if not isinstance(comparison, dict) or comparison.get("item_id") != "GEN-PROD-061":
        raise ValueError("comparison_result must be a GEN-PROD-061 Comparison Record")
    if data["comparison_sha256"] != comparison.get("comparison_sha256"):
        raise ValueError("comparison_sha256 does not bind the supplied comparison result")
    if comparison.get("upstream_variants_sha256") != data["variants_package_sha256"]:
        raise ValueError("comparison was computed against a different variants package")
    front = comparison.get("pareto_front")
    if not isinstance(front, list) or not front:
        raise ValueError("comparison result must contain a non-empty pareto_front")
    return comparison


def _validate_gate(gate: object, expected_item: str) -> dict:
    if not isinstance(gate, dict) or gate.get("item_id") != expected_item:
        raise ValueError(f"gate_results[{expected_item}] must be a {expected_item} Gate Record")
    status = gate.get("gate_status")
    if status not in ("PASS", "FAIL", "WAIVED"):
        raise ValueError(f"gate_results[{expected_item}].gate_status is invalid")
    if gate.get("upstream_variants_sha256") != _UPSTREAM_SHA:
        raise ValueError(f"gate_results[{expected_item}] was computed against a "
                         "different variants package")
    return gate


_UPSTREAM_SHA = ""


def _tokens(text: str) -> set[str]:
    return {token for token in text.lower().split() if token}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _check_diversity(package: dict) -> None:
    """Reject near-duplicate concept variants before selection.

    Doshi & Hauser (2024): generative AI raises individual creativity but
    reduces collective diversity; selection must therefore verify real
    diversity, not trust the variant count (method: distinct dramatic
    engines + conservative near-duplicate detection on loglines).
    """
    variants = package.get("variants", [])
    if len(variants) < 2:
        return
    conflicts = {str(v.get("central_conflict", "")).strip().lower() for v in variants}
    protagonists = {str(v.get("protagonist", "")).strip().lower() for v in variants}
    if len(conflicts) < MIN_DISTINCT_CONFLICTS:
        raise ValueError(
            f"HOMOGENIZATION: variants share fewer than {MIN_DISTINCT_CONFLICTS} "
            "distinct central_conflict values; generate genuinely different "
            "dramatic engines before selection (Doshi & Hauser 2024)")
    if len(protagonists) < MIN_DISTINCT_PROTAGONISTS:
        raise ValueError(
            f"HOMOGENIZATION: variants share fewer than {MIN_DISTINCT_PROTAGONISTS} "
            "distinct protagonist values; diversify protagonists before selection")
    for i, a in enumerate(variants):
        tokens_a = _tokens(str(a.get("logline", "")))
        for b in variants[i + 1:]:
            similarity = _jaccard(tokens_a, _tokens(str(b.get("logline", ""))))
            if similarity > MAX_LOGLINE_SIMILARITY:
                raise ValueError(
                    f"HOMOGENIZATION: loglines of {a['variant_id']} and "
                    f"{b['variant_id']} are near-duplicates "
                    f"(Jaccard similarity {similarity:.2f} > {MAX_LOGLINE_SIMILARITY})")


def select_concept(data: dict) -> dict:
    """Record a selection after verifying Pareto-front, diversity and gates."""
    global _UPSTREAM_SHA
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    unknown = set(data) - INPUT_FIELDS
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")

    package = _validate_upstream(data)
    _check_diversity(package)
    _UPSTREAM_SHA = data["variants_package_sha256"]
    try:
        comparison = _validate_comparison(data)
        variant_ids = [v["variant_id"] for v in package["variants"]]
        selected = _req(data["selected_variant_id"], "selected_variant_id")
        if selected not in variant_ids:
            raise ValueError(f"selected_variant_id {selected} is not in the variants package")

        if selected not in comparison["pareto_front"]:
            raise ValueError(
                f"{selected} is dominated in the GEN-PROD-061 comparison and can never be "
                "selected; produce a new comparison or choose a non-dominated variant")

        gates = data["gate_results"]
        if not isinstance(gates, dict) or set(gates) != set(MANDATORY_GATES + (CONDITIONAL_GATE,)):
            raise ValueError("gate_results must contain exactly the five gate records "
                             "GEN-PROD-062..066")
        binding = {}
        for item_id in MANDATORY_GATES:
            gate = _validate_gate(gates[item_id], item_id)
            if gate["gate_status"] != "PASS":
                raise ValueError(f"mandatory gate {item_id} is {gate['gate_status']}, not PASS")
            binding[item_id] = gate["gate_sha256"]

        conditional = _validate_gate(gates[CONDITIONAL_GATE], CONDITIONAL_GATE)
        if conditional["gate_status"] == "PASS":
            binding[CONDITIONAL_GATE] = {"gate_sha256": conditional["gate_sha256"],
                                         "disposition": "PASSED"}
        elif conditional["gate_status"] == "WAIVED":
            waiver = conditional.get("waiver")
            if not isinstance(waiver, dict) or not isinstance(waiver.get("reason"), str) \
                    or not waiver["reason"].strip():
                raise ValueError("WAIVED series gate requires a documented reason")
            binding[CONDITIONAL_GATE] = {
                "gate_sha256": conditional["gate_sha256"],
                "disposition": "WAIVED",
                "waiver_reason": waiver["reason"].strip(),
                "waiver_authority": waiver.get("authority"),
            }
        else:
            raise ValueError("conditional gate GEN-PROD-066 is FAIL; selection is blocked")

        decided_by = _req(data["decided_by"], "decided_by")
        authority_role = _req(data["authority_role"], "authority_role")
        decided_on = _req(data["decided_on"], "decided_on")
        try:
            date.fromisoformat(decided_on)
        except ValueError:
            raise ValueError("decided_on must be a real ISO date YYYY-MM-DD") from None
        rationale = _req(data["decision_rationale"], "decision_rationale")

        author = package.get("author")
        checker_names = {gates[item_id].get("checked_by") for item_id in MANDATORY_GATES}
        if decided_by == author or decided_by in checker_names:
            raise ValueError("decided_by must be an authority independent of the author "
                             "and the gate checkers")
    finally:
        _UPSTREAM_SHA = ""

    selected_variant = next(v for v in package["variants"] if v["variant_id"] == selected)
    result = {
        "item_id": "GEN-PROD-067",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "project_id": package.get("project_id"),
        "upstream_synopsis_sha256": package.get("upstream_synopsis_sha256"),
        "upstream_variants_sha256": data["variants_package_sha256"],
        "comparison_sha256": data["comparison_sha256"],
        "pareto_front": comparison["pareto_front"],
        "selected_variant_id": selected,
        "selected_variant": selected_variant,
        "not_selected_front_candidates": [v for v in comparison["pareto_front"] if v != selected],
        "gate_binding": binding,
        "decision": {
            "decided_by": decided_by,
            "authority_role": authority_role,
            "decided_on": decided_on,
            "decision_rationale": rationale,
        },
        "selection_status": "SELECTED_PENDING_APPROVAL",
        "approval_status": "NOT_APPROVED",
        "guardrails": [
            "The module never chooses between non-dominated alternatives; the named authority decides under the owner mandate (РШ-028/РШ-029).",
            "A dominated or vetoed variant can never be selected, even by an authority.",
            "Mandatory gates 062-065 must be PASS; 066 must be PASS or consciously WAIVED.",
            "All upstream SHA-256 bindings are verified before the record is issued.",
            "The diversity guard rejects near-duplicate variants (Doshi & Hauser 2024): distinct dramatic engines and protagonists are required; logline similarity above 0.8 blocks selection.",
            "Approval of the selection is a separate gate (GEN-PROD-069); screenplay approval remains with the user (РШ-027, AS-LC-7).",
        ],
    }
    result["selection_sha256"] = _sha256(result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        out = json.dumps(select_concept(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-067 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
