#!/usr/bin/env python3
"""Append-only, hash-chained WTIE decision history (stdlib only)."""
import hashlib
import json
import os
import time
from contextlib import contextmanager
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
    chunks = data.splitlines(keepends=True)
    has_torn_tail = bool(chunks and not chunks[-1].endswith(b"\n"))
    complete_chunks = chunks[:-1] if has_torn_tail else chunks
    previous = "0" * 64
    count = 0
    verified_bytes = 0
    for number, chunk in enumerate(complete_chunks, 1):
        raw = chunk[:-1] if chunk.endswith(b"\n") else chunk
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
        verified_bytes += len(chunk)
    if has_torn_tail:
        return {"valid": False, "records": count, "verified_records": count,
                "head_hash": previous, "error": "TRUNCATED_FINAL_RECORD",
                "verified_prefix_bytes": verified_bytes,
                "unverified_tail_bytes": len(chunks[-1])}
    return {"valid": True, "records": count, "head_hash": previous}

@contextmanager
def _exclusive_ledger_lock(path, timeout=30.0):
    """Cross-process advisory lock; lock file is separate from append-only data."""
    lock_path = Path(str(path) + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    acquired = False
    deadline = time.monotonic() + timeout
    try:
        if os.name == "nt":
            import msvcrt
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"\0")
            while time.monotonic() < deadline:
                try:
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    acquired = True
                    break
                except OSError:
                    time.sleep(0.025)
        else:
            import fcntl
            while time.monotonic() < deadline:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    acquired = True
                    break
                except BlockingIOError:
                    time.sleep(0.025)
        if not acquired:
            raise LedgerError("timed out acquiring ledger writer lock")
        yield
    finally:
        if acquired:
            if os.name == "nt":
                import msvcrt
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def append_decision(path, *, project_id, profile_id, version, event, payload, actor,
                    idempotency_key=None, lock_timeout=30.0):
    required = (project_id, profile_id, version, event, actor)
    if not all(isinstance(x, str) and x.strip() for x in required):
        raise LedgerError("project_id, profile_id, version, event and actor are required")
    if event not in {"PROPOSED", "APPROVED", "RECLASSIFIED", "REJECTED", "SUPERSEDED"}:
        raise LedgerError("unsupported decision event")
    if not isinstance(payload, dict):
        raise LedgerError("payload must be an object")
    if idempotency_key is not None and (
        not isinstance(idempotency_key, str) or not idempotency_key.strip()
    ):
        raise LedgerError("idempotency_key must be non-empty")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # The lock covers verification, idempotency lookup, transition validation,
    # sequence allocation and append. This prevents competing writers from
    # allocating the same sequence or forking the hash chain.
    with _exclusive_ledger_lock(path, timeout=lock_timeout):
        state = verify_ledger(path)
        if not state["valid"]:
            raise LedgerError("ledger integrity failure: " + state["error"])
        records = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        if idempotency_key is not None:
            prior = next((r for r in records if r.get("idempotency_key") == idempotency_key), None)
            if prior:
                same = (prior.get("project_id"), prior.get("profile_id"), prior.get("version"),
                        prior.get("event"), prior.get("payload")) == (
                        project_id, profile_id, version, event, payload)
                if not same:
                    raise LedgerError("idempotency key reused for a different event")
                return prior

        history = [r for r in records
                   if r["project_id"] == project_id and r["profile_id"] == profile_id]
        last = history[-1] if history else None
        if event == "PROPOSED" and last and last["event"] not in {"REJECTED", "SUPERSEDED"}:
            raise LedgerError("proposal requires a new profile_id or a terminal prior event")
        if event == "APPROVED" and (
            last is None or last["event"] not in {"PROPOSED", "RECLASSIFIED"} or last["version"] != version
        ):
            raise LedgerError("approval must follow a proposal of the same version")
        if event == "RECLASSIFIED" and (
            last is None or last["event"] != "APPROVED" or last["version"] == version
        ):
            raise LedgerError("reclassification must follow an approved prior version and use a new version")
        if event == "REJECTED" and (
            last is None or last["event"] != "PROPOSED" or last["version"] != version
        ):
            raise LedgerError("rejection must follow a proposal of the same version")
        if event == "SUPERSEDED" and (last is None or last["event"] != "APPROVED"):
            raise LedgerError("only an approved profile can be superseded")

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


def inspect_recovery(path):
    """Describe the verified prefix; never truncates, repairs, or appends."""
    state = verify_ledger(path)
    if state["valid"]:
        return {"status": "CLEAN", "verified_records": state["records"],
                "head_hash": state["head_hash"], "mutation_performed": False}
    if state["error"] == "TRUNCATED_FINAL_RECORD":
        return {"status": "RECOVERY_CANDIDATE",
                "verified_records": state["verified_records"],
                "verified_prefix_bytes": state["verified_prefix_bytes"],
                "unverified_tail_bytes": state["unverified_tail_bytes"],
                "head_hash": state["head_hash"],
                "requires_explicit_operator_approval": True,
                "mutation_performed": False}
    return {"status": "BLOCKED_CORRUPTION", "error": state["error"],
            "verified_records": state["records"],
            "line": state.get("line"), "mutation_performed": False}


def recover_torn_tail(path, *, backup_path, recovered_path,
                      approved_by, approval_id, approval_granted=False):
    """Create forensic backup and a verified-prefix copy; never rewrite source."""
    if approval_granted is not True:
        raise LedgerError("explicit operator approval is required")
    if not all(isinstance(v, str) and v.strip()
               for v in (approved_by, approval_id)):
        raise LedgerError("approved_by and approval_id are required")
    source = Path(path)
    backup = Path(backup_path)
    recovered = Path(recovered_path)
    if not source.is_file():
        raise LedgerError("source ledger does not exist")
    if backup.resolve() == source.resolve() or recovered.resolve() == source.resolve():
        raise LedgerError("recovery outputs must not overwrite the source")
    if backup.resolve() == recovered.resolve():
        raise LedgerError("backup and recovered paths must differ")

    with _exclusive_ledger_lock(source):
        original = source.read_bytes()
        state = verify_ledger(source)
        if state["valid"]:
            raise LedgerError("source ledger is already clean")
        if state.get("error") != "TRUNCATED_FINAL_RECORD":
            raise LedgerError("only a torn final record is eligible for this recovery")
        prefix_size = state["verified_prefix_bytes"]
        prefix = original[:prefix_size]
        if not prefix.endswith(b"\n") and prefix:
            raise LedgerError("verified prefix boundary is not a complete record")
        backup.parent.mkdir(parents=True, exist_ok=True)
        recovered.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation makes existing forensic evidence impossible to overwrite.
        backup_fd = os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
        try:
            with os.fdopen(backup_fd, "wb", closefd=False) as stream:
                stream.write(original)
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            os.close(backup_fd)
        recovered_fd = os.open(recovered, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            with os.fdopen(recovered_fd, "wb", closefd=False) as stream:
                stream.write(prefix)
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            os.close(recovered_fd)

    backup_hash = hashlib.sha256(backup.read_bytes()).hexdigest()
    recovered_hash = hashlib.sha256(recovered.read_bytes()).hexdigest()
    recovered_state = verify_ledger(recovered)
    if not recovered_state["valid"] or recovered_state["records"] != state["verified_records"]:
        raise LedgerError("recovered copy failed independent verification")
    return {
        "status": "RECOVERED_COPY_VERIFIED",
        "source_path": str(source),
        "backup_path": str(backup),
        "recovered_path": str(recovered),
        "source_sha256": hashlib.sha256(original).hexdigest(),
        "backup_sha256": backup_hash,
        "recovered_file_sha256": recovered_hash,
        "recovered_head_hash": recovered_state["head_hash"],
        "recovered_records": recovered_state["records"],
        "discarded_unverified_tail_bytes": state["unverified_tail_bytes"],
        "approved_by": approved_by,
        "approval_id": approval_id,
        "source_mutated": False,
        "recovery_event_appended": False,
        "note": "Recovery evidence is returned to the caller; no event is appended to the damaged source."
    }
