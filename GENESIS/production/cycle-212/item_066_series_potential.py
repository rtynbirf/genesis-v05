#!/usr/bin/env python3
"""GEN-PROD-066: series/franchise-potential gate (conditional).

Source title (verbatim): «Проверка возможности развития идеи в серию или
франшизу, если это предусмотрено.»

This is the only conditional concept gate. When a series or franchise is
planned, every variant needs a recorded verdict with a serial dramatic
engine. When no series is planned, the gate is WAIVED — but a WAIVED gate
is never a PASS: it requires a documented reason and a named authority,
and downstream consumers must treat it as consciously not applicable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SOURCE_ID = 66
SOURCE_TITLE = ("Проверка возможности развития идеи в серию или франшизу, "
                "если это предусмотрено.")
ALGORITHM_VERSION = "1.0.0"
GATE_TYPE = "SERIES_FRANCHISE_POTENTIAL"
VERDICTS = ("PASS", "FAIL")
INPUT_FIELDS = {
    "variants_package",
    "variants_package_sha256",
    "series_planned",
    "waiver",
    "checks",
    "checked_by",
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
    variants = package.get("variants")
    if not isinstance(variants, list) or not variants:
        raise ValueError("upstream package must contain variants")
    return package


def _validate_waiver(waiver: object) -> dict:
    if not isinstance(waiver, dict):
        raise ValueError("series_planned=false requires a waiver object")
    unknown = set(waiver) - {"reason", "authority"}
    if unknown:
        raise ValueError(f"waiver: unknown fields {sorted(unknown)}")
    reason = _req(waiver.get("reason"), "waiver.reason")
    authority = _req(waiver.get("authority"), "waiver.authority")
    return {"reason": reason, "authority": authority}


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
            raise ValueError(f"checks[{i}].verdict must be one of {list(VERDICTS)}")
        refs = item["evidence_refs"]
        if not isinstance(refs, list) or not refs or any(
                not isinstance(x, str) or not x.strip() for x in refs):
            raise ValueError(f"checks[{i}].evidence_refs must be a non-empty list of strings")
        if verdict == "PASS":
            engine = _req(item.get("serial_engine"), f"checks[{i}].serial_engine")
            record = {
                "variant_id": vid,
                "verdict": verdict,
                "serial_engine": engine,
                "evidence_refs": [x.strip() for x in refs],
            }
        else:
            findings = item.get("findings", [])
            if not isinstance(findings, list) or not findings or any(
                    not isinstance(x, str) or not x.strip() for x in findings):
                raise ValueError(f"checks[{i}]: FAIL requires non-empty findings")
            record = {
                "variant_id": vid,
                "verdict": verdict,
                "findings": [x.strip() for x in findings],
                "evidence_refs": [x.strip() for x in refs],
            }
        seen.add(vid)
        normalized.append(record)
    return sorted(normalized, key=lambda x: x["variant_id"])


def check_series_potential(data: dict) -> dict:
    """Compile the conditional series/franchise gate.

    Deterministic and idempotent; never invents franchise potential and
    never converts WAIVED into PASS.
    """
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    unknown = set(data) - INPUT_FIELDS
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")
    package = _validate_upstream(data)

    planned = data["series_planned"]
    if not isinstance(planned, bool):
        raise ValueError("series_planned must be a boolean")

    if planned is False:
        waiver = _validate_waiver(data["waiver"])
        if data["checks"] not in (None, []):
            raise ValueError("checks must be empty when the gate is waived")
        result = {
            "item_id": "GEN-PROD-066",
            "source_title": SOURCE_TITLE,
            "algorithm_version": ALGORITHM_VERSION,
            "gate_type": GATE_TYPE,
            "applicable": False,
            "series_planned": False,
            "project_id": package.get("project_id"),
            "upstream_variants_sha256": data["variants_package_sha256"],
            "waiver": waiver,
            "gate_status": "WAIVED",
            "guardrails": [
                "WAIVED is never a PASS: the gate is consciously not applicable.",
                "Waiver requires a documented reason and a named authority.",
                "If series work starts later, a new series-potential check is required before stage 5.",
            ],
        }
        result["gate_sha256"] = _sha256(result)
        return result

    if data.get("waiver") is not None:
        raise ValueError("waiver is only allowed when series_planned=false")
    variant_ids = [v["variant_id"] for v in package["variants"]]
    checks = _validate_checks(data, variant_ids, _req(package.get("author"), "package.author"))
    per_variant = {c["variant_id"]: c["verdict"] for c in checks}
    gate_status = "PASS" if all(v == "PASS" for v in per_variant.values()) else "FAIL"

    result = {
        "item_id": "GEN-PROD-066",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "gate_type": GATE_TYPE,
        "applicable": True,
        "series_planned": True,
        "project_id": package.get("project_id"),
        "upstream_variants_sha256": data["variants_package_sha256"],
        "checked_by": data["checked_by"].strip(),
        "checks": checks,
        "per_variant": per_variant,
        "gate_status": gate_status,
        "guardrails": [
            "When a series is planned, every variant needs a recorded verdict.",
            "PASS requires an explicitly described serial dramatic engine.",
            "The checker must be independent of the package author.",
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
        out = json.dumps(check_series_potential(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-066 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
