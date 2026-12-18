"""Read-only normalization of GENESIS validator and Markdown QC reports."""
from __future__ import annotations
import re
import hashlib
from typing import Any
SCHEMA = "aaps.quality-evidence-observation"
SCHEMA_VERSION = "0.2.0"
class QualityEvidenceError(ValueError):
    """Invalid source report or missing provenance."""
def _required(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise QualityEvidenceError(f"{field} must be a non-empty string")
    return value.strip()
def parse_quality_report(report_text: str, *, source_system: str, source_path: str,
                         source_revision: str, report_date: str | None = None,
                         domain: str = "unspecified") -> dict[str, Any]:
    """Parse explicit validator verdict lines and Markdown QC table verdicts."""
    if not isinstance(report_text, str) or not report_text.strip():
        raise QualityEvidenceError("report_text must be non-empty text")
    system, path, revision = (_required(source_system, "source_system"),
        _required(source_path, "source_path"), _required(source_revision, "source_revision"))
    checks = []
    lines = report_text.splitlines()
    verdict_words = {"PASS", "FAIL", "WARN"}
    verdict_headers = {"verdict", "вердикт", "результат", "status"}
    active_verdict_column = None
    for line_no, line in enumerate(lines, start=1):
        match = re.match(r"^\s*\[(PASS|FAIL|WARN)\]\s+(.+?)\s*$", line, re.I)
        if match:
            body = match.group(2)
            name, sep, detail = body.partition(" — ")
            checks.append({"check_id": f"report-line-{line_no}", "name": name.strip(),
                "verdict": match.group(1).upper(), "detail": detail.strip() if sep else "",
                "source_line": line_no, "format": "validator_log"})
            active_verdict_column = None
            continue
        if "|" not in line:
            active_verdict_column = None
            continue
        cells = [re.sub(r"[*_]", "", cell).strip() for cell in line.strip().strip("|").split("|")]
        normalized = [cell.casefold() for cell in cells]
        if any(header in verdict_headers for header in normalized):
            active_verdict_column = next(i for i, cell in enumerate(normalized) if cell in verdict_headers)
            continue
        if all(not cell or re.fullmatch(r"[-: ]+", cell) for cell in cells):
            continue
        if active_verdict_column is not None and active_verdict_column < len(cells):
            verdict = cells[active_verdict_column].upper()
            if verdict in verdict_words:
                label = " / ".join(cell for i, cell in enumerate(cells)
                                   if i != active_verdict_column and cell)
                checks.append({"check_id": f"report-line-{line_no}",
                    "name": label or f"QC row {line_no}", "verdict": verdict,
                    "detail": "", "source_line": line_no, "format": "markdown_table"})
    declared = None
    m = re.search(r"PASS\s*[=:]\s*(\d+)\s+FAIL\s*[=:]\s*(\d+)\s+WARN\s*[=:]\s*(\d+)", report_text, re.I)
    if m:
        declared = {"PASS": int(m.group(1)), "FAIL": int(m.group(2)), "WARN": int(m.group(3))}
    else:
        m = re.search(r"(\d+)\s+PASS\s*/\s*(\d+)\s+FAIL(?:\s*/\s*(\d+)\s+WARN)?", report_text, re.I)
        if m:
            declared = {"PASS": int(m.group(1)), "FAIL": int(m.group(2)), "WARN": int(m.group(3) or 0)}
    observed = {v: sum(c["verdict"] == v for c in checks) for v in ("PASS", "FAIL", "WARN")}
    if not checks:
        verdict, status = "UNKNOWN", "unrecognized_report_format"
    elif observed["FAIL"]:
        verdict, status = "FAIL", "explicit_failures_observed"
    elif observed["WARN"]:
        verdict, status = "WARN", "explicit_warnings_observed"
    else:
        verdict, status = "PASS", "explicit_passes_observed"
    if declared is not None and declared != observed:
        status = "declared_totals_do_not_match_parsed_checks"
        verdict = "UNKNOWN"
    return {"schema": SCHEMA, "schema_version": SCHEMA_VERSION, "observation_mode": "read_only",
        "source": {"system": system, "path": path, "revision": revision,
                   "report_date": report_date, "domain": domain,
                   "content_sha256": hashlib.sha256(report_text.encode("utf-8")).hexdigest()},
        "summary": {"verdict": verdict, "evidence_status": status,
                    "parsed_check_count": len(checks), "observed_totals": observed,
                    "declared_totals": declared},
        "checks": checks,
        "policy": {"source_report_is_not_reexecuted": True,
                   "historical_report_is_not_live_health": True,
                   "technical_pass_is_not_human_acceptance": True,
                   "release_readiness_is_not_inferred": True,
                   "unrecognized_format_maps_to_unknown": True,
                   "source_is_not_mutated": True}}
