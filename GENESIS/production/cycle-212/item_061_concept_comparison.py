#!/usr/bin/env python3
"""GEN-PROD-061: multi-dimensional concept comparison over a Pareto front.

Source title (verbatim): «Сравнение концепций по оригинальности, выразительности,
реализуемости и потенциалу.»

This module computes the Pareto-dominance relation between author-supplied
concept variants using four independently graded dimensions. It never
aggregates the dimensions into a single scalar quality score: GENESIS 3.1
forbids reducing film quality to one number (decision AS-RV-8). It also never
selects a winner: selection is a separate decision recorded by GEN-PROD-067.

A variant A dominates a variant B if and only if A is not worse than B on all
four dimensions and strictly better on at least one. The Pareto front is the
set of variants that are not dominated by any other variant.

Wave 2 (world-practice integration, 2026-12-22): the comparison accepts an
optional ``critical_thresholds`` map implementing the classic outranking
veto (discordance) principle of MCDA practice — the ELECTRE family of
outranking methods (Roy; Figueira et al., State of the Art Surveys). A
variant graded below a declared critical threshold on any dimension is
excluded from the Pareto front even when not dominated. This mirrors the
governance rule AS-RV-8: a critical failure blocks acceptance regardless of
other scores. Thresholds are declared BEFORE the comparison runs, not chosen
after seeing the result (AS-RV-9: the acceptance contract is fixed in
advance and never adjusted to fit an outcome).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SOURCE_ID = 61
SOURCE_TITLE = "Сравнение концепций по оригинальности, выразительности, реализуемости и потенциалу."
ALGORITHM_VERSION = "1.1.0"

DIMENSIONS = ("originality", "expressiveness", "feasibility", "potential")
MIN_LEVEL, MAX_LEVEL = 0, 5
INPUT_FIELDS = {
    "variants_package",
    "variants_package_sha256",
    "assessments",
    "assessor",
    "independent_reviewer",
}
OPTIONAL_FIELDS = {
    "critical_thresholds",
}


def _req(value: object, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: non-empty string required")
    return value.strip()


def _sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def dominates(a: dict, b: dict) -> tuple[bool, list[str]]:
    """Return (a dominates b, dimensions where a is strictly better)."""
    strictly_better = [d for d in DIMENSIONS if a[d] > b[d]]
    not_worse = all(a[d] >= b[d] for d in DIMENSIONS)
    return not_worse and bool(strictly_better), strictly_better


def _validate_upstream(data: dict) -> dict:
    package = data["variants_package"]
    if not isinstance(package, dict):
        raise ValueError("variants_package must be an object")
    if package.get("item_id") != "GEN-PROD-060":
        raise ValueError("upstream must be a GEN-PROD-060 Concept Variants Package")
    if package.get("selection_status") != "NOT_SELECTED":
        raise ValueError("comparison runs before selection: selection_status must be NOT_SELECTED")
    if package.get("approval_status") != "NOT_APPROVED":
        raise ValueError("upstream package must not be pre-approved")
    declared = data["variants_package_sha256"]
    _req(declared, "variants_package_sha256")
    actual = package.get("variants_sha256")
    if actual != declared:
        raise ValueError("variants_package_sha256 does not bind the supplied package")
    variants = package.get("variants")
    if not isinstance(variants, list) or not variants:
        raise ValueError("upstream package must contain variants")
    return package


def _validate_assessments(data: dict, variant_ids: list[str]) -> list[dict]:
    assessments = data["assessments"]
    if not isinstance(assessments, list) or len(assessments) != len(variant_ids):
        raise ValueError("one assessment per variant is required")
    assessor = _req(data["assessor"], "assessor")
    reviewer = _req(data["independent_reviewer"], "independent_reviewer")
    if assessor == reviewer:
        raise ValueError("assessor and independent reviewer must differ")
    seen: set[str] = set()
    normalized: list[dict] = []
    for i, item in enumerate(assessments):
        if not isinstance(item, dict):
            raise ValueError(f"assessments[{i}] must be an object")
        for key in ("variant_id", "dimensions", "rationale", "evidence_refs", "assessed_by"):
            if key not in item:
                raise ValueError(f"assessments[{i}].{key} is required")
        vid = _req(item["variant_id"], f"assessments[{i}].variant_id")
        if vid in seen:
            raise ValueError(f"duplicate assessment for variant {vid}")
        if vid not in variant_ids:
            raise ValueError(f"assessment references unknown variant {vid}")
        if _req(item["assessed_by"], f"assessments[{i}].assessed_by") != assessor:
            raise ValueError(f"assessments[{i}].assessed_by must equal assessor")
        _req(item["rationale"], f"assessments[{i}].rationale")
        refs = item["evidence_refs"]
        if not isinstance(refs, list) or not refs or any(
                not isinstance(x, str) or not x.strip() for x in refs):
            raise ValueError(f"assessments[{i}].evidence_refs must be a non-empty list of strings")
        dims = item["dimensions"]
        if not isinstance(dims, dict) or set(dims) != set(DIMENSIONS):
            raise ValueError(
                f"assessments[{i}].dimensions must contain exactly {list(DIMENSIONS)}")
        for d, level in dims.items():
            if isinstance(level, bool) or not isinstance(level, int) \
                    or not MIN_LEVEL <= level <= MAX_LEVEL:
                raise ValueError(
                    f"assessments[{i}].dimensions.{d} must be an integer {MIN_LEVEL}..{MAX_LEVEL}")
        seen.add(vid)
        normalized.append({
            "variant_id": vid,
            "dimensions": {d: dims[d] for d in DIMENSIONS},
            "rationale": item["rationale"].strip(),
            "evidence_refs": [x.strip() for x in refs],
            "assessed_by": assessor,
        })
    return sorted(normalized, key=lambda x: x["variant_id"])


def _validate_critical_thresholds(data: dict) -> dict[str, int]:
    """Validate the optional outranking veto map (dimension -> minimum level)."""
    raw = data.get("critical_thresholds")
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("critical_thresholds must be an object of dimension -> minimum level")
    unknown = set(raw) - set(DIMENSIONS)
    if unknown:
        raise ValueError(f"critical_thresholds has unknown dimensions {sorted(unknown)}")
    for dim, level in raw.items():
        if isinstance(level, bool) or not isinstance(level, int) \
                or not MIN_LEVEL <= level <= MAX_LEVEL:
            raise ValueError(
                f"critical_thresholds.{dim} must be an integer {MIN_LEVEL}..{MAX_LEVEL}")
    return {dim: raw[dim] for dim in DIMENSIONS if dim in raw}


def compare_concepts(data: dict) -> dict:
    """Compile the Pareto comparison for a Concept Variants Package.

    Inputs are explicit human-supplied per-dimension grades. The module
    computes the dominance relation deterministically and idempotently; it
    performs no creative rewriting and no scalar aggregation. Optional
    critical thresholds apply the outranking veto: a variant below a
    declared critical level is removed from the front with a recorded
    reason, and the veto map is echoed into the record verbatim.
    """
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    allowed = INPUT_FIELDS | OPTIONAL_FIELDS
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")
    package = _validate_upstream(data)
    variant_ids = [v["variant_id"] for v in package["variants"]]
    assessments = _validate_assessments(data, variant_ids)
    thresholds = _validate_critical_thresholds(data)

    vetoed: list[dict] = []
    vetoed_ids: set[str] = set()
    if thresholds:
        for a in assessments:
            for dim, min_level in thresholds.items():
                if a["dimensions"][dim] < min_level:
                    vetoed.append({
                        "variant_id": a["variant_id"],
                        "dimension": dim,
                        "level": a["dimensions"][dim],
                        "critical_threshold": min_level,
                    })
                    vetoed_ids.add(a["variant_id"])
                    break
    vetoed.sort(key=lambda x: x["variant_id"])

    pairs = []
    dominated_ids: set[str] = set()
    for a in assessments:
        dominated_by = []
        for b in assessments:
            if a["variant_id"] == b["variant_id"]:
                continue
            dom, strictly = dominates(b["dimensions"], a["dimensions"])
            if dom:
                dominated_by.append(b["variant_id"])
                dominated_ids.add(a["variant_id"])
                pairs.append({
                    "dominates": b["variant_id"],
                    "dominated": a["variant_id"],
                    "strictly_better_in": strictly,
                })
    pairs.sort(key=lambda p: (p["dominates"], p["dominated"]))
    front = sorted(a["variant_id"] for a in assessments
                   if a["variant_id"] not in dominated_ids
                   and a["variant_id"] not in vetoed_ids)

    result = {
        "item_id": "GEN-PROD-061",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "project_id": package.get("project_id"),
        "upstream_variants_sha256": data["variants_package_sha256"],
        "dimensions": list(DIMENSIONS),
        "grading_scale": {"min": MIN_LEVEL, "max": MAX_LEVEL,
                          "semantics": "higher is better, human-supplied ordinal grade"},
        "assessor": data["assessor"].strip(),
        "independent_reviewer": data["independent_reviewer"].strip(),
        "assessments": assessments,
        "dominance_pairs": pairs,
        "pareto_front": front,
        "dominated_variants": sorted(dominated_ids),
        "critical_thresholds": thresholds,
        "vetoed_variants": vetoed,
        "selection_status": "NOT_SELECTED",
        "approval_status": "NOT_APPROVED",
        "guardrails": [
            "Dimensions are never aggregated into a single scalar quality score; GENESIS 3.1 forbids a scalar AI-score.",
            "Ordinal grades are human judgments recorded as evidence; they do not prove artistic originality by themselves.",
            "The module computes the dominance relation only; choosing the concept is a separate decision (GEN-PROD-067).",
            "Variants outside the Pareto front stay preserved in the package and may be restored by a later decision with a new comparison.",
            "Optional critical thresholds apply the outranking veto (ELECTRE discordance): a variant below a declared critical level never sits on the front; thresholds are declared before the comparison, never adjusted after it.",
        ],
    }
    result["comparison_sha256"] = _sha256(result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        out = json.dumps(compare_concepts(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-061 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
