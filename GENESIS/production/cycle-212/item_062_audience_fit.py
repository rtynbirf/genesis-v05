#!/usr/bin/env python3
"""GEN-PROD-062: audience-fit gate over concept variants.

Source title (verbatim): «Проверка соответствия аудитории.»

Independent reviewers record a PASS/FAIL verdict per variant against the
declared target audience. This gate is mandatory: WAIVED is not an allowed
verdict, and the producer of a variant (the author) can never be its only
judge. The module validates the review evidence; it does not invent
audience research or repair a failed concept.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SOURCE_ID = 62
SOURCE_TITLE = "Проверка соответствия аудитории."
ALGORITHM_VERSION = "1.0.0"
GATE_TYPE = "AUDIENCE_FIT"
VERDICTS = ("PASS", "FAIL")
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


def _validate_checks(data: dict, variant_ids: list[str], declared_audience: str,
                     author: str) -> list[dict]:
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
        for key in ("variant_id", "verdict", "declared_audience", "evidence_refs"):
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
        if _req(item["declared_audience"], f"checks[{i}].declared_audience") != declared_audience:
            raise ValueError(f"checks[{i}].declared_audience must restate the brief "
                             f"audience exactly: {declared_audience!r}")
        refs = item["evidence_refs"]
        if not isinstance(refs, list) or not refs or any(
                not isinstance(x, str) or not x.strip() for x in refs):
            raise ValueError(f"checks[{i}].evidence_refs must be a non-empty list of strings")
        findings = item.get("findings", [])
        if verdict == "FAIL":
            if not isinstance(findings, list) or not findings or any(
                    not isinstance(x, str) or not x.strip() for x in findings):
                raise ValueError(f"checks[{i}]: FAIL requires non-empty findings")
        else:
            notes = _req(item.get("audience_alignment_notes"), f"checks[{i}].audience_alignment_notes")
        seen.add(vid)
        record = {
            "variant_id": vid,
            "verdict": verdict,
            "declared_audience": declared_audience,
            "evidence_refs": [x.strip() for x in refs],
        }
        if verdict == "PASS":
            record["audience_alignment_notes"] = item["audience_alignment_notes"].strip()
        else:
            record["findings"] = [x.strip() for x in findings]
        normalized.append(record)
    return sorted(normalized, key=lambda x: x["variant_id"])


def check_audience_fit(data: dict) -> dict:
    """Compile the audience-fit gate for a Concept Variants Package."""
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    unknown = set(data) - INPUT_FIELDS
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")
    package = _validate_upstream(data)
    brief = package.get("variant_brief", {})
    declared_audience = _req(brief.get("target_audience"), "variant_brief.target_audience")
    variant_ids = [v["variant_id"] for v in package["variants"]]
    checks = _validate_checks(data, variant_ids, declared_audience,
                              _req(package.get("author"), "package.author"))

    per_variant = {c["variant_id"]: c["verdict"] for c in checks}
    gate_status = "PASS" if all(v == "PASS" for v in per_variant.values()) else "FAIL"

    result = {
        "item_id": "GEN-PROD-062",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "gate_type": GATE_TYPE,
        "applicable": True,
        "project_id": package.get("project_id"),
        "upstream_variants_sha256": data["variants_package_sha256"],
        "declared_audience": declared_audience,
        "checked_by": data["checked_by"].strip(),
        "checks": checks,
        "per_variant": per_variant,
        "gate_status": gate_status,
        "guardrails": [
            "Mandatory gate: WAIVED is not an allowed verdict for audience fit.",
            "The checker must be independent of the package author; producer self-judgment is forbidden.",
            "The declared audience is restated verbatim in every check for traceability.",
            "PASS records alignment notes; FAIL records concrete findings; neither invents audience research.",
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
        out = json.dumps(check_audience_fit(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-062 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
