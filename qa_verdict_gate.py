"""QA Verdict Gate — fail-closed acceptance for independent QA reports."""
from __future__ import annotations

QA_VERDICT_STATUSES = frozenset({"PASS", "FAIL", "UNKNOWN"})
QA_SCHEMA_PREFIX = "GENESIS-MEDIA-QA"


def is_qa_report(value: object) -> bool:
    if not isinstance(value, dict):
        return False
    schema = value.get("schema")
    if isinstance(schema, str) and schema.startswith(QA_SCHEMA_PREFIX):
        return True
    if "status" in value and "failures" in value and "evidence" in value:
        return True
    return False


def assert_qa_verdicts(outputs: dict) -> None:
    """Raise ValueError unless every QA report in outputs has status PASS."""
    for name, value in outputs.items():
        if not is_qa_report(value):
            continue
        status = value.get("status")
        if status not in QA_VERDICT_STATUSES:
            raise ValueError(
                f"QA verdict gate: {name} has invalid or missing status "
                f"(expected PASS|FAIL|UNKNOWN, got {status!r})"
            )
        if status != "PASS":
            failures = value.get("failures") or []
            detail = ", ".join(str(f) for f in failures) if failures else status
            raise ValueError(
                f"QA verdict gate: {name} status={status} blocks acceptance ({detail})"
            )
