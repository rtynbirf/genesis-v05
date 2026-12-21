#!/usr/bin/env python3
"""GEN-PROD-068: assemble the Concept Package and freeze the acceptance contract.

Source title (verbatim): «Формирование Concept Package.»

The Concept Package is the canonical machine-readable truth of the selected
concept: the chosen variant, the full SHA-256 lineage back to the synopsis,
and the acceptance contract that is frozen BEFORE production starts
(frozen_before_production=true). The frozen contract fixes the hard
constraints and the L0-L3 gate structure of the GENESIS 3.1 acceptance
pipeline. Assembling the package never approves the concept: approval is
GEN-PROD-069.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SOURCE_ID = 68
SOURCE_TITLE = "Формирование Concept Package."
ALGORITHM_VERSION = "1.0.0"
MANDATORY_GATES = ("GEN-PROD-062", "GEN-PROD-063", "GEN-PROD-064", "GEN-PROD-065")
CONDITIONAL_GATE = "GEN-PROD-066"
INPUT_FIELDS = {
    "selection_record",
    "selection_sha256",
    "gate_results",
    "packaged_by",
    "packaged_on",
    "acceptance_contract",
}

# V1 vertical-slice hard values (GENESIS 3.1 TZ, §3.3)
V1_DURATION_RANGE = [60.0, 120.0]
V1_RESOLUTION = "3840x2160"
V1_MAX_RETRY_BUDGET = 3


def _req(value: object, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: non-empty string required")
    return value.strip()


def _sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_selection(data: dict) -> dict:
    selection = data["selection_record"]
    if not isinstance(selection, dict) or selection.get("item_id") != "GEN-PROD-067":
        raise ValueError("selection_record must be a GEN-PROD-067 Concept Selection Record")
    if data["selection_sha256"] != selection.get("selection_sha256"):
        raise ValueError("selection_sha256 does not bind the supplied selection record")
    if selection.get("selection_status") != "SELECTED_PENDING_APPROVAL":
        raise ValueError("selection record must be SELECTED_PENDING_APPROVAL")
    if selection.get("approval_status") != "NOT_APPROVED":
        raise ValueError("selection record must not carry a prior approval")
    return selection


def _validate_frozen_contract(contract: object) -> dict:
    if not isinstance(contract, dict):
        raise ValueError("acceptance_contract must be an object")
    unknown = set(contract) - {
        "duration_range_seconds", "resolution", "rights_clean",
        "max_retry_budget_per_shot",
    }
    if unknown:
        raise ValueError(f"acceptance_contract: unknown fields {sorted(unknown)}")
    duration = contract.get("duration_range_seconds")
    if duration != V1_DURATION_RANGE:
        raise ValueError(f"acceptance_contract.duration_range_seconds must be {V1_DURATION_RANGE} "
                         "for the V1 vertical slice")
    if contract.get("resolution") != V1_RESOLUTION:
        raise ValueError(f"acceptance_contract.resolution must be {V1_RESOLUTION} for V1")
    if contract.get("rights_clean") is not True:
        raise ValueError("acceptance_contract.rights_clean must be true")
    budget = contract.get("max_retry_budget_per_shot")
    if isinstance(budget, bool) or not isinstance(budget, int) \
            or not 1 <= budget <= V1_MAX_RETRY_BUDGET:
        raise ValueError(f"acceptance_contract.max_retry_budget_per_shot must be an integer "
                         f"1..{V1_MAX_RETRY_BUDGET}")
    return {
        "duration_range_seconds": list(duration),
        "resolution": contract["resolution"],
        "rights_clean": True,
        "max_retry_budget_per_shot": budget,
    }


def assemble_concept_package(data: dict) -> dict:
    """Assemble the Concept Package with the frozen acceptance contract."""
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    unknown = set(data) - INPUT_FIELDS
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")

    selection = _validate_selection(data)
    gates = data["gate_results"]
    if not isinstance(gates, dict) or set(gates) != set(MANDATORY_GATES + (CONDITIONAL_GATE,)):
        raise ValueError("gate_results must contain exactly the five gate records "
                         "GEN-PROD-062..066")
    binding = {}
    for item_id in MANDATORY_GATES:
        gate = gates[item_id]
        if not isinstance(gate, dict) or gate.get("item_id") != item_id:
            raise ValueError(f"gate_results[{item_id}] must be a {item_id} Gate Record")
        if gate.get("gate_status") != "PASS":
            raise ValueError(f"mandatory gate {item_id} is not PASS")
        if gate.get("upstream_variants_sha256") != selection["upstream_variants_sha256"]:
            raise ValueError(f"gate_results[{item_id}] was computed against a different "
                             "variants package")
        binding[item_id] = gate["gate_sha256"]
    conditional = gates[CONDITIONAL_GATE]
    if not isinstance(conditional, dict) or conditional.get("item_id") != CONDITIONAL_GATE:
        raise ValueError(f"gate_results[{CONDITIONAL_GATE}] must be a Gate Record")
    if conditional.get("upstream_variants_sha256") != selection["upstream_variants_sha256"]:
        raise ValueError(f"gate_results[{CONDITIONAL_GATE}] was computed against a different "
                         "variants package")
    if conditional.get("gate_status") == "PASS":
        binding[CONDITIONAL_GATE] = {"gate_sha256": conditional["gate_sha256"],
                                     "disposition": "PASSED"}
    elif conditional.get("gate_status") == "WAIVED":
        waiver = conditional.get("waiver", {})
        binding[CONDITIONAL_GATE] = {
            "gate_sha256": conditional["gate_sha256"],
            "disposition": "WAIVED",
            "waiver_reason": waiver.get("reason"),
            "waiver_authority": waiver.get("authority"),
        }
    else:
        raise ValueError("conditional gate GEN-PROD-066 is FAIL; package assembly is blocked")

    packaged_by = _req(data["packaged_by"], "packaged_by")
    packaged_on = _req(data["packaged_on"], "packaged_on")
    try:
        from datetime import date
        date.fromisoformat(packaged_on)
    except ValueError:
        raise ValueError("packaged_on must be a real ISO date YYYY-MM-DD") from None

    frozen = _validate_frozen_contract(data["acceptance_contract"])

    concept = dict(selection["selected_variant"])
    concept_id = f"{selection['project_id']}-CONCEPT-{selection['selected_variant_id']}"
    lineage = {
        "GEN-PROD-059_synopsis_sha256": selection.get("upstream_synopsis_sha256"),
        "GEN-PROD-060_variants_sha256": selection["upstream_variants_sha256"],
        "GEN-PROD-061_comparison_sha256": selection["comparison_sha256"],
        "gates": binding,
        "GEN-PROD-067_selection_sha256": selection["selection_sha256"],
    }

    result = {
        "item_id": "GEN-PROD-068",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "concept_id": concept_id,
        "project_id": selection["project_id"],
        "concept": concept,
        "lineage": lineage,
        "frozen_acceptance_contract": {
            "contract_id": "ACCEPTANCE_CONTRACT_V1",
            "frozen_before_production": True,
            "frozen_at_item": "GEN-PROD-068",
            "hard_constraints": frozen,
            "gates": {
                "L0_technical": {"decodability": 1.0, "zero_corrupt_frames": True},
                "L1_structural": {"otio_coverage": 1.0, "scene_adherence": True},
                "L2_artistic": {"narrative_causality_verified": True,
                                "human_signoff": True},
                "L3_audience": {"t1_child_comprehension_passed": True},
            },
            "judge_ensemble": {
                "min_distinct_model_families": 3,
                "self_preference_bias_elimination": True,
            },
        },
        "packaged_by": packaged_by,
        "packaged_on": packaged_on,
        "package_status": "ASSEMBLED_PENDING_APPROVAL",
        "approval_status": "NOT_APPROVED",
        "guardrails": [
            "The acceptance contract is frozen here and cannot be relaxed after production starts.",
            "A waived conditional gate is recorded with its reason and authority, never silently.",
            "The Concept Package is not an approval; approval is a separate human gate (GEN-PROD-069).",
            "After approval the package hash becomes the concept_package_ref consumed by GEN-PROD-070.",
        ],
    }
    result["concept_package_sha256"] = _sha256(result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        out = json.dumps(assemble_concept_package(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-068 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
