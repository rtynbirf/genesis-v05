"""Read-only normalization of existing GENESIS quality reports.

This adapter parses report text into evidence observations. It does not run
validators, inspect media, mutate GENESIS, decide release readiness or approve
assets. Source revision must be supplied by the caller.
"""
from __future__ import annotations

import re
from typing import Any

SCHEMA = "aaps.quality-evidence-observation"
SCHEMA_VERSION = "0.1.0"
VERDICTS = {"PASS", "FAIL", "WARN", "UNKNOWN"}


class QualityEvidenceError(ValueError):
    """Invalid source report or missing provenance."""


def _required(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise QualityEvidenceError(f"{field} must be a non-empty string")
    return value.strip()


def parse_quality_report(
    report_text: str,
    *,
    source_system: str,
    source_path: str,
    source_revision: str,
    report_date: str | None = None,
    domain: str = "unspecified",
) -> dict[str, Any]:
    """Parse explicit verdict lines while preserving report provenance.

    Recognized line formats:
      [PASS] Check name — details
      [FAIL] Check name — details
      [WARN] Check name — details
    Unrecognized report formats produce an UNKNOWN summary, never a PASS.
    """
    if not isinstance(report_text, str) or not report_text.strip():
        raise QualityEvidenceError("report_text must be non-empty text")
    system = _required(source_system, "source_system")
    path = _required(source_path, "source_path")
    revision = _required(source_revision, "source_revision")

    checks = []
    for line_no, line in enumerate(report_text.splitlines(), start=1):
        match = re.match(r"^\s*\[(PASS|FAIL|WARN)\]\s+(.+?)\s*$", line)
        if match:
            body = match.group(2)
            name, sep, detail = body.partition(" — ")
            checks.append({
                "check_id": f"report-line-{line_no}",
                "name": name.strip(),
                "verdict": match.group(1),
                "detail": detail.strip() if sep else "",
                "source_line": line_no,
            })

    totals = re.search(r"PASS\s*[=:]\s*(\d+)\s+FAIL\s*[=:]\s*(\d+)\s+WARN\s*[=:]\s*(\d+)", report_text)
    if totals:
        declared = {"PASS": int(totals.group(1)), "FAIL": int(totals.group(2)), "WARN": int(totals.group(3))}
    else:
        declared = None

    if checks:
        verdict = "FAIL" if any(c["verdict"] == "FAIL" for c in checks) else (
            "WARN" if any(c["verdict"] == "WARN" for c in checks) else "PASS"
        )
        evidence_status = "parsed_explicit_check_lines"
    else:
        verdict = "UNKNOWN"
        evidence_status = "unrecognized_report_format"

    if declared is not None and sum(declared.values()) == 0:
        verdict = "UNKNOWN"
        evidence_status = "inconsistent_empty_declared_totals"

    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "observation_mode": "read_only",
        "source": {
            "system": system,
            "path": path,
            "revision": revision,
            "report_date": report_date,
            "domain": domain,
        },
        "summary": {
            "verdict": verdict,
            "evidence_status": evidence_status,
            "parsed_check_count": len(checks),
            "declared_totals": declared,
        },
        "checks": checks,
        "policy": {
            "source_report_is_not_reexecuted": True,
            "historical_report_is_not_live_health": True,
            "technical_pass_is_not_human_acceptance": True,
            "release_readiness_is_not_inferred": True,
            "unrecognized_format_maps_to_unknown": True,
            "source_is_not_mutated": True,
        },
    }
