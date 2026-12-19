"""Event-sourced process lifecycle with evidence-gated state transitions."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path

INITIAL = "DRAFT"
STATES = {
    "DRAFT", "READY", "RUNNING", "BLOCKED", "VERIFYING",
    "ACCEPTED", "REJECTED", "RECOVERY_REQUIRED", "SUPERSEDED",
}
TRANSITIONS = {
    "DRAFT": {"READY", "REJECTED"},
    "READY": {"RUNNING", "BLOCKED", "REJECTED"},
    "RUNNING": {"VERIFYING", "BLOCKED", "RECOVERY_REQUIRED", "REJECTED"},
    "BLOCKED": {"READY", "RUNNING", "REJECTED", "RECOVERY_REQUIRED"},
    "VERIFYING": {"ACCEPTED", "RUNNING", "REJECTED", "RECOVERY_REQUIRED"},
    "RECOVERY_REQUIRED": {"READY", "RUNNING", "REJECTED"},
    "ACCEPTED": {"SUPERSEDED"},
    "REJECTED": {"READY"},
    "SUPERSEDED": set(),
}


class ProcessStateMachine:
    """Derive current state from an append-only transition ledger."""

    def __init__(self, ledger):
        self.ledger = Path(ledger)

    def history(self, process_id):
        if not self.ledger.exists():
            return []
        rows = []
        with self.ledger.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                    if row["process_id"] == process_id:
                        rows.append(row)
                except Exception as exc:
                    raise ValueError(f"invalid state ledger line {number}: {exc}") from exc
        return rows

    def current(self, process_id):
        rows = self.history(process_id)
        return rows[-1]["to_state"] if rows else INITIAL

    def version(self, process_id):
        return len(self.history(process_id))

    def transition(self, process_id, to_state, *, expected_version, reason,
                   evidence=(), verification_state="UNKNOWN", idempotency_key,
                   actor="unspecified"):
        if to_state not in STATES:
            raise ValueError(f"unknown process state: {to_state}")
        if not process_id or not reason or not idempotency_key:
            raise ValueError("process_id, reason and idempotency_key are required")
        rows = self.history(process_id)
        if any(row["idempotency_key"] == idempotency_key for row in rows):
            raise ValueError("duplicate idempotency_key")
        if expected_version != len(rows):
            raise ValueError(f"stale process version: expected {expected_version}, actual {len(rows)}")
        from_state = rows[-1]["to_state"] if rows else INITIAL
        if to_state not in TRANSITIONS[from_state]:
            raise ValueError(f"illegal process transition: {from_state} -> {to_state}")
        evidence = tuple(evidence)
        if to_state == "ACCEPTED":
            if from_state != "VERIFYING" or not evidence or verification_state != "PASS":
                raise ValueError("ACCEPTED requires VERIFYING, evidence and PASS")
        if to_state == "REJECTED" and verification_state not in {"FAIL", "UNKNOWN", "BLOCKED"}:
            raise ValueError("REJECTED requires a recorded non-PASS verification state")
        row = {
            "process_id": process_id,
            "version": len(rows) + 1,
            "from_state": from_state,
            "to_state": to_state,
            "reason": reason,
            "evidence": list(evidence),
            "verification_state": verification_state,
            "idempotency_key": idempotency_key,
            "actor": actor,
            "occurred_at": datetime.now(timezone.utc).isoformat(),
        }
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger.open("a", encoding="utf-8", newline="\\n") as stream:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\\n")
            stream.flush()
            os.fsync(stream.fileno())
        return row
