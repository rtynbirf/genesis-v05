#!/usr/bin/env python3
"""GEN-PROD-063: dramatic-potential gate over concept variants.

Source title (verbatim): «Проверка драматургического потенциала.»

Independent reviewers verify that each variant carries a grounded dramatic
engine: a central conflict whose resolution is grounded by necessity or
probability (Aristotelian causality, GENESIS 3.1 h_Causality), explicit
stakes, a protagonist goal and an opposing force. PASS requires the
reviewer to declare the causal grounding explicitly. The gate is
mandatory: WAIVED is not an allowed verdict.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SOURCE_ID = 63
SOURCE_TITLE = "Проверка драматургического потенциала."
ALGORITHM_VERSION = "1.0.0"
GATE_TYPE = "DRAMATIC_POTENTIAL"
VERDICTS = ("PASS", "FAIL")
CAUSAL_GROUNDS = ("necessity", "probability")
INPUT_FIELDS = {"variants_package", "variants_package_sha256", "checks", "checked_by"}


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
    variants = package.get("variants")
    if not isinstance(variants, list) or not variants:
        raise ValueError("upstream package must contain variants")
    return package


def _non_empty_refs(value: object, key: str) -> bool:
    return isinstance(value, list) and bool(value) and all(
        isinstance(x, str) and x.strip() for x in value)


def _validate_checks(data: dict, variant_ids: list[str], author: str) -> list[dict]:
    checker = _req(data["checked_by"], "checked_by")
    if checker == author:
        raise ValueError("checked_by must be an independent reviewer, not the author")
    checks = data["checks"]
    if not isinstance(checks, list) or len(checks) != len(variant_ids):
        raise ValueError("one check per variant is required")
    seen: set[str] = set()
    normalized: list[dict] = []
    for i, item in enumerate(checks):
        if not isinstance(item, dict):
            raise ValueError(f"checks[{i}] must be an object")
        for key in ("variant_id", "verdict", "evidence_refs"):
            if key not in item:
                raise ValueError(f"checks[{i}].{key} is required")
        vid = _req(item["variant_id"], f"checks[{i}].variant_id")
        if vid in seen:
            raise ValueError(f"duplicate check for variant {vid}")
        if vid not in variant_ids:
            raise ValueError(f"check references unknown variant {vid}")
        verdict = item["verdict"]
        if verdict not in VERDICTS:
            raise ValueError(f"checks[{i}].verdict must be one of {list(VERDICTS)}; "
                             "this gate cannot be waived")
        refs = item["evidence_refs"]
        if not _non_empty_refs(refs, f"checks[{i}].evidence_refs"):
            raise ValueError(f"checks[{i}].evidence_refs must be a non-empty list of strings")
        findings = item.get("findings", [])
        if verdict == "PASS":
            grounding = item.get("conflict_grounding")
            if grounding not in CAUSAL_GROUNDS:
                raise ValueError(
                    f"checks[{i}].conflict_grounding must be one of {list(CAUSAL_GROUNDS)} "
                    "for PASS (Aristotelian necessity or probability)")
            stakes = _req(item.get("stakes"), f"checks[{i}].stakes")
            record = {
                "variant_id": vid,
                "verdict": verdict,
                "conflict_grounding": grounding,
                "stakes": stakes,
                "evidence_refs": [x.strip() for x in refs],
            }
        else:
            if not isinstance(findings, list) or not findings or any(
                    not isinstance(x, str) or not x.strip() for x in findings):
                raise ValueError(f"checks[{i}]: FAIL requires non-empty findings")
            grounding = item.get("conflict_grounding", "unsupported")
            if grounding not in CAUSAL_GROUNDS + ("unsupported",):
                raise ValueError(f"checks[{i}].conflict_grounding is invalid")
            record = {
                "variant_id": vid,
                "verdict": verdict,
                "conflict_grounding": grounding,
                "findings": [x.strip() for x in findings],
                "evidence_refs": [x.strip() for x in refs],
            }
        seen.add(vid)
        normalized.append(record)
    return sorted(normalized, key=lambda x: x["variant_id"])


def check_dramatic_potential(data: dict) -> dict:
    """Compile the dramatic-potential gate for a Concept Variants Package."""
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    unknown = set(data) - INPUT_FIELDS
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")
    package = _validate_upstream(data)
    variant_ids = [v["variant_id"] for v in package["variants"]]
    checks = _validate_checks(data, variant_ids, _req(package.get("author"), "package.author"))

    per_variant = {c["variant_id"]: c["verdict"] for c in checks}
    gate_status = "PASS" if all(v == "PASS" for v in per_variant.values()) else "FAIL"

    result = {
        "item_id": "GEN-PROD-063",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "gate_type": GATE_TYPE,
        "applicable": True,
        "project_id": package.get("project_id"),
        "upstream_variants_sha256": data["variants_package_sha256"],
        "checked_by": data["checked_by"].strip(),
        "checks": checks,
        "per_variant": per_variant,
        "gate_status": gate_status,
        "guardrails": [
            "Mandatory gate: WAIVED is not an allowed verdict for dramatic potential.",
            "PASS must declare the causal grounding: necessity or probability; unsupported conflict cannot pass.",
            "The checker must be independent of the package author.",
            "The module validates recorded review evidence; it does not grade drama or rewrite concepts.",
        ],
    }
    result["gate_sha256"] = _sha256(result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        out = json.dumps(check_dramatic_potential(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-063 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
