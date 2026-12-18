#!/usr/bin/env python3
"""Append-only, hash-chained WTIE decision history (stdlib only)."""
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

class LedgerError(ValueError):
    pass

def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def verify_ledger(path):
    path = Path(path)
    if not path.exists():
        return {"valid": True, "records": 0, "head_hash": "0" * 64}
    data = path.read_bytes()
    if data and not data.endswith(b"\n"):
        return {"valid": False, "records": 0, "error": "TRUNCATED_FINAL_RECORD"}
    previous = "0" * 64
    count = 0
    for number, raw in enumerate(data.splitlines(), 1):
        try:
            record = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            return {"valid": False, "records": count, "error": "INVALID_JSON", "line": number}
        if not isinstance(record, dict):
            return {"valid": False, "records": count, "error": "RECORD_NOT_OBJECT", "line": number}
        supplied = record.pop("record_hash", None)
        required = {"sequence", "project_id", "profile_id", "version", "event", "actor", "created_at", "previous_hash", "payload"}
        if not required.issubset(record):
            return {"valid": False, "records": count, "error": "MISSING_FIELDS", "line": number}
        if record.get("sequence") != count + 1:
            return {"valid": False, "records": count, "error": "INVALID_SEQUENCE", "line": number}
        if not isinstance(record.get("payload"), dict):
            return {"valid": False, "records": count, "error": "INVALID_PAYLOAD", "line": number}
        if record.get("previous_hash") != previous:
            return {"valid": False, "records": count, "error": "BROKEN_CHAIN", "line": number}
        expected = hashlib.sha256(_canonical(record).encode("utf-8")).hexdigest()
        if supplied != expected:
            return {"valid": False, "records": count, "error": "HASH_MISMATCH", "line": number}
        previous = supplied
        count += 1
    return {"valid": True, "records": count, "head_hash": previous}

def append_decision(path, *, project_id, profile_id, version, event, payload, actor, idempotency_key=None):
    required = (project_id, profile_id, version, event, actor)
    if not all(isinstance(x, str) and x.strip() for x in required):
        raise LedgerError("project_id, profile_id, version, event and actor are required")
    if event not in {"PROPOSED", "APPROVED", "RECLASSIFIED", "REJECTED", "SUPERSEDED"}:
        raise LedgerError("unsupported decision event")
    if not isinstance(payload, dict):
        raise LedgerError("payload must be an object")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    state = verify_ledger(path)
    if not state["valid"]:
        raise LedgerError("ledger integrity failure: " + state["error"])
    records = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    if idempotency_key is not None:
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise LedgerError("idempotency_key must be non-empty")
        prior = next((r for r in records if r.get("idempotency_key") == idempotency_key), None)
        if prior:
            if (prior.get("project_id"), prior.get("profile_id"), prior.get("version"), prior.get("event"), prior.get("payload")) != (project_id, profile_id, version, event, payload):
                raise LedgerError("idempotency key reused for a different event")
            return prior
    previous_version = next((r["version"] for r in reversed(records)
                             if r["project_id"] == project_id and r["profile_id"] == profile_id), None)
    if event == "RECLASSIFIED" and previous_version is None:
        raise LedgerError("cannot reclassify without prior history")
    if event == "RECLASSIFIED" and previous_version == version:
        raise LedgerError("reclassification must create a new version")
    body = {
        "sequence": len(records) + 1, "project_id": project_id,
        "profile_id": profile_id, "version": version, "event": event,
        "actor": actor, "created_at": datetime.now(timezone.utc).isoformat(),
        "previous_hash": state["head_hash"], "payload": payload,
        "idempotency_key": idempotency_key,
    }
    body["record_hash"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    encoded = (_canonical(body) + "\n").encode("utf-8")
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
    try:
        if os.write(fd, encoded) != len(encoded):
            raise OSError("short append; ledger recovery required")
        os.fsync(fd)
    finally:
        os.close(fd)
    return body


def latest_profile_snapshot(path, *, project_id, profile_id):
    """Return latest recorded profile snapshot without mutating the ledger."""
    state = verify_ledger(path)
    if not state["valid"]:
        raise LedgerError("ledger integrity failure: " + state["error"])
    path = Path(path)
    if not path.exists():
        return None
    for raw in reversed(path.read_text(encoding="utf-8").splitlines()):
        record = json.loads(raw)
        if record["project_id"] == project_id and record["profile_id"] == profile_id:
            snapshot = record["payload"].get("profile_snapshot")
            if snapshot is None:
                return None
            if not isinstance(snapshot, dict):
                raise LedgerError("profile_snapshot must be an object")
            return {"event": record["event"], "version": record["version"],
                    "record_hash": record["record_hash"], "profile": snapshot}
    return None


def record_profile_proposal(path, *, project_id, profile_id, version, profile, actor,
                            idempotency_key=None):
    if not isinstance(profile, dict) or profile.get("status") not in {
        "READY_FOR_APPROVAL", "NEEDS_HUMAN_REVIEW"
    }:
        raise LedgerError("proposal must be an unapproved WTIE profile")
    return append_decision(path, project_id=project_id, profile_id=profile_id,
                           version=version, event="PROPOSED",
                           payload={"profile_snapshot": profile}, actor=actor,
                           idempotency_key=idempotency_key)


def record_profile_approval(path, *, project_id, profile_id, version, approved_profile,
                            actor, idempotency_key=None):
    if not isinstance(approved_profile, dict) or approved_profile.get("status") != "APPROVED":
        raise LedgerError("approval event requires an APPROVED WTIE profile")
    return append_decision(path, project_id=project_id, profile_id=profile_id,
                           version=version, event="APPROVED",
                           payload={"profile_snapshot": approved_profile}, actor=actor,
                           idempotency_key=idempotency_key)


def record_profile_reclassification(path, *, project_id, profile_id, version,
                                    proposed_profile, impact_report, actor,
                                    idempotency_key=None):
    if not isinstance(proposed_profile, dict) or proposed_profile.get("status") not in {
        "READY_FOR_APPROVAL", "NEEDS_HUMAN_REVIEW"
    }:
        raise LedgerError("reclassification requires an unapproved WTIE proposal")
    if not isinstance(impact_report, dict) or impact_report.get("approval_required") is not True:
        raise LedgerError("reclassification requires an Impact Analysis approval gate")
    return append_decision(path, project_id=project_id, profile_id=profile_id,
                           version=version, event="RECLASSIFIED",
                           payload={"profile_snapshot": proposed_profile,
                                    "impact_report": impact_report},
                           actor=actor, idempotency_key=idempotency_key)
