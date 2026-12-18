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
        supplied = record.pop("record_hash", None)
        if record.get("previous_hash") != previous:
            return {"valid": False, "records": count, "error": "BROKEN_CHAIN", "line": number}
        expected = hashlib.sha256(_canonical(record).encode("utf-8")).hexdigest()
        if supplied != expected:
            return {"valid": False, "records": count, "error": "HASH_MISMATCH", "line": number}
        previous = supplied
        count += 1
    return {"valid": True, "records": count, "head_hash": previous}

def append_decision(path, *, project_id, profile_id, version, event, payload, actor):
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
