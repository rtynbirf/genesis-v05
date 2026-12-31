#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS Intent Envelope v1 — durable dispatch contract between Intent and Runtime.

Closes the crash window that exists between "executor spawned" and "executor
recorded as started".  The rule set is deliberately fail-closed:

1. A DISPATCH_INTENT record is made durable (fsync) BEFORE any side effect.
2. Only then may the executor be spawned, and STARTED be recorded.
3. If the dispatcher or the executor dies between durable events, the state of
   the operation is UNKNOWN.  It is never silently retried.
4. Re-dispatch of an UNKNOWN operation is allowed ONLY with independent
   NOT_EXECUTED evidence (produced by someone other than the payload producer)
   AUTHENTICATED by a trusted identity mechanism: a signed-evidence/1
   document verified against the operator's Ed25519 key registry
   (signed_evidence_v01; criterion law art. 6 — the verifier holds no
   witness secret). Bare declarations never authorize re-dispatch.
5. Delivery is at-least-once with deduplication by idempotency_key;
   exactly-once is explicitly NOT promised.

The envelope wraps a contract-valid asset from asset_contract_v1 (single
mandatory production contract) and adds the transport/dispatch layer:
idempotency key, executor lease, durable journal events and the recovery
decision matrix.

Journal is an append-only JSONL file.  Every append is a single write() call
followed by fsync of the file and of the directory entry.  Cross-process locks
serialize every read/modify/write lifecycle transition, including dedupe,
STARTED, FINISHED and recovery evidence recording.  A torn tail line (possible
after a hard kill) is discarded on load; a corrupt middle line is a hard error.
Recovery never executes or retries work; it only evaluates and records its
fail-closed recovery decision in this journal.

This module has no external dependencies.
"""
from __future__ import annotations

import fcntl
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from functools import wraps
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ENVELOPE_SCHEMA_VERSION = "1.0"

# Dispatch lifecycle.  DISPATCH_INTENT is durable before any side effect.
DISPATCH_STATUSES = {"DISPATCH_INTENT", "STARTED", "SUCCEEDED", "FAILED", "UNKNOWN", "CANCELLED"}

TRANSITIONS = {
    "DISPATCH_INTENT": {"STARTED"},
    "STARTED": {"SUCCEEDED", "FAILED"},
}

JOURNAL_EVENT_NAMES = {
    "DISPATCH_INTENT", "STARTED", "FINISHED", "NOT_EXECUTED_EVIDENCE",
    "UNKNOWN_MARKED", "CANCELLED",
}

EXECUTOR_FIELDS = {"pid", "host", "worker", "lease_token"}

DEFAULT_LEASE_SECONDS = 600

_ISO_RE = None  # built lazily; see _parse_utc


# --------------------------------------------------------------------------
# asset_contract_v1 loading (payload validation is delegated, not duplicated)
# --------------------------------------------------------------------------

def _load_asset_contract():
    mod = sys.modules.get("asset_contract_v1")
    if mod is not None and hasattr(mod, "validate_asset"):
        return mod
    path = Path(__file__).resolve().parent / "GENESIS" / "production" / "cycle-212" / "asset_contract_v1.py"
    spec = importlib.util.spec_from_file_location("asset_contract_v1", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"asset_contract_v1 not loadable from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["asset_contract_v1"] = mod
    spec.loader.exec_module(mod)
    return mod


def canonical_bytes(value: Any) -> bytes:
    return _load_asset_contract().canonical_bytes(value)


def compute_digest(value: Any) -> str:
    return _load_asset_contract().compute_digest(value)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_utc(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def _non_empty_str(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: non-empty string required")


# --------------------------------------------------------------------------
# Idempotency
# --------------------------------------------------------------------------

def idempotency_key(payload: dict) -> str:
    """Stable key of the logical operation.

    Two dispatches of the same logical operation (same intent, same producer
    identity and parameters, same input and content digests) produce the same
    key regardless of envelope_id, timestamps or attempt number.
    """
    ac = _load_asset_contract()
    ac.validate_asset(payload)  # a key over an invalid payload is meaningless
    material = {
        "intent_ref": payload["intent_ref"],
        "asset_type": payload["asset_type"],
        "producer": {
            "name": payload["producer"]["name"],
            "version": payload["producer"]["version"],
            "reproducibility": payload["producer"]["reproducibility"],
            "params": payload["producer"]["params"],
        },
        "inputs": sorted(payload["inputs"]),
        "dependencies": sorted(payload["dependencies"]),
        "content_digest": payload["content_digest"],
    }
    return compute_digest(material)


# --------------------------------------------------------------------------
# Envelope construction and validation
# --------------------------------------------------------------------------

def make_envelope(
    payload: dict,
    *,
    attempt: int = 1,
    envelope_id: str | None = None,
    executor: dict | None = None,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
    now_utc: str | None = None,
) -> dict:
    """Build a contract-valid envelope; payload must satisfy asset_contract_v1."""
    ac = _load_asset_contract()
    ac.validate_asset(payload)
    now = now_utc or utc_now_iso()
    envelope = {
        "schema_version": ENVELOPE_SCHEMA_VERSION,
        "envelope_id": envelope_id or f"ENV-{uuid.uuid4().hex[:12]}",
        "idempotency_key": idempotency_key(payload),
        "attempt": int(attempt),
        "payload": payload,
        "dispatch": {
            "status": "DISPATCH_INTENT",
            "dispatched_at_utc": now,
            "started_at_utc": None,
            "finished_at_utc": None,
            "lease_deadline_utc": None,
            "executor": dict(executor or {}),
        },
        "evidence": [],
    }
    validate_envelope(envelope)
    return envelope


def validate_envelope(env: Any) -> None:
    """Strict validation.  Raises ValueError on any violation (fail-closed)."""
    if not isinstance(env, dict):
        raise ValueError("envelope must be a JSON object")
    required = {"schema_version", "envelope_id", "idempotency_key", "attempt", "payload", "dispatch", "evidence"}
    missing = required - set(env)
    if missing:
        raise ValueError(f"envelope: missing required fields: {sorted(missing)}")
    extra = set(env) - required
    if extra:
        raise ValueError(f"envelope: unknown fields: {sorted(extra)}")

    if env["schema_version"] != ENVELOPE_SCHEMA_VERSION:
        raise ValueError(f"schema_version: expected {ENVELOPE_SCHEMA_VERSION}")
    _non_empty_str(env["envelope_id"], "envelope_id")
    if not isinstance(env["attempt"], int) or isinstance(env["attempt"], bool) or env["attempt"] < 1:
        raise ValueError("attempt: positive integer required")

    payload = env["payload"]
    _load_asset_contract().validate_asset(payload)  # payload side is strictly validated

    if env["idempotency_key"] != idempotency_key(payload):
        raise ValueError("idempotency_key does not match payload (binding violation)")

    dispatch = env["dispatch"]
    if not isinstance(dispatch, dict) or set(dispatch) - {
        "status", "dispatched_at_utc", "started_at_utc", "finished_at_utc",
        "lease_deadline_utc", "executor",
    }:
        raise ValueError("dispatch: invalid structure")
    status = dispatch["status"]
    if status not in DISPATCH_STATUSES:
        raise ValueError(f"dispatch.status: must be one of {sorted(DISPATCH_STATUSES)}")

    _non_empty_str(dispatch["dispatched_at_utc"], "dispatch.dispatched_at_utc")
    timestamps = {
        "started_at_utc": dispatch.get("started_at_utc"),
        "finished_at_utc": dispatch.get("finished_at_utc"),
        "lease_deadline_utc": dispatch.get("lease_deadline_utc"),
    }
    for name, value in timestamps.items():
        if value is None:
            continue
        _non_empty_str(value, f"dispatch.{name}")
        try:
            _parse_utc(value)
        except ValueError as exc:
            raise ValueError(f"dispatch.{name}: UTC ISO-8601 required") from exc

    executor = dispatch["executor"]
    if not isinstance(executor, dict) or set(executor) - EXECUTOR_FIELDS:
        raise ValueError("dispatch.executor: invalid structure")
    for name, value in executor.items():
        _non_empty_str(value, f"dispatch.executor.{name}")

    # lifecycle consistency
    if status == "DISPATCH_INTENT":
        if any(timestamps.values()):
            raise ValueError("DISPATCH_INTENT: no started/finished/lease timestamps allowed")
    if status == "STARTED":
        if timestamps["started_at_utc"] is None or timestamps["finished_at_utc"] is not None:
            raise ValueError("STARTED: started_at_utc required, finished_at_utc forbidden")
    if status in {"SUCCEEDED", "FAILED"}:
        if timestamps["started_at_utc"] is None or timestamps["finished_at_utc"] is None:
            raise ValueError(f"{status}: started_at_utc and finished_at_utc required")

    evidence = env["evidence"]
    if not isinstance(evidence, list):
        raise ValueError("evidence: array required")
    for i, item in enumerate(evidence):
        validate_evidence(item, payload, field=f"evidence[{i}]")


def _evidence_selfcheck(item: Any, target_key: str, producer_name: str, *, field: str = "evidence") -> None:
    """Verify evidence WITHOUT the full payload (recovery-time path).

    Checks structure, kind, key binding, probe digest binding and declared producer
    inequality. This does not authenticate the producer identity.
    """
    if not isinstance(item, dict) or set(item) - {
        "evidence_id", "kind", "target_idempotency_key", "sha256", "probe", "producer",
    }:
        raise ValueError(f"{field}: invalid structure")
    _non_empty_str(item.get("evidence_id"), f"{field}.evidence_id")
    if item.get("kind") != "not_executed":
        raise ValueError(f"{field}.kind: only 'not_executed' evidence is accepted")
    if item.get("target_idempotency_key") != target_key:
        raise ValueError(f"{field}.target_idempotency_key: does not bind to the operation")
    _non_empty_str(item.get("producer"), f"{field}.producer")
    if item["producer"] == producer_name:
        raise ValueError(f"{field}.producer: evidence producer must be independent of payload producer")
    probe = item.get("probe")
    if not isinstance(probe, dict):
        raise ValueError(f"{field}.probe: object required")
    if set(probe) - {"checked_at_utc", "method", "observed"}:
        raise ValueError(f"{field}.probe: invalid structure")
    _non_empty_str(probe.get("checked_at_utc"), f"{field}.probe.checked_at_utc")
    try:
        _parse_utc(probe["checked_at_utc"])
    except ValueError as exc:
        raise ValueError(f"{field}.probe.checked_at_utc: UTC ISO-8601 required") from exc
    _non_empty_str(probe.get("method"), f"{field}.probe.method")
    if not isinstance(probe.get("observed"), str):
        raise ValueError(f"{field}.probe.observed: string required")
    if item.get("sha256") != compute_digest(probe):
        raise ValueError(f"{field}.sha256: does not match probe (tamper-evident binding)")


def validate_evidence(item: Any, payload: dict, *, field: str = "evidence") -> None:
    """Evidence must be self-verifying and independent of the payload producer."""
    _evidence_selfcheck(item, idempotency_key(payload), payload["producer"]["name"], field=field)


def make_not_executed_evidence(
    payload: dict,
    *,
    evidence_id: str,
    producer: str,
    method: str,
    observed: str,
    checked_at_utc: str | None = None,
) -> dict:
    """Build a self-checking NOT_EXECUTED declaration, not an authenticated identity proof."""
    probe = {
        "checked_at_utc": checked_at_utc or utc_now_iso(),
        "method": method,
        "observed": observed,
    }
    item = {
        "evidence_id": evidence_id,
        "kind": "not_executed",
        "target_idempotency_key": idempotency_key(payload),
        "sha256": compute_digest(probe),
        "probe": probe,
        "producer": producer,
    }
    validate_evidence(item, payload)
    return item


# --------------------------------------------------------------------------
# Pure lifecycle transitions (state builders)
# --------------------------------------------------------------------------

def mark_started(envelope: dict, *, now_utc: str | None = None,
                 lease_seconds: int = DEFAULT_LEASE_SECONDS) -> dict:
    """Record STARTED: the executor is (probably) running; lease deadline set."""
    dispatch = envelope["dispatch"]
    if dispatch["status"] not in TRANSITIONS or "STARTED" not in TRANSITIONS[dispatch["status"]]:
        raise ValueError(f"transition to STARTED not allowed from {dispatch['status']}")
    now = now_utc or utc_now_iso()
    deadline = (_parse_utc(now) + timedelta(seconds=lease_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
    dispatch["status"] = "STARTED"
    dispatch["started_at_utc"] = now
    dispatch["lease_deadline_utc"] = deadline
    validate_envelope(envelope)
    return envelope


def mark_finished(envelope: dict, outcome: str, *, now_utc: str | None = None) -> dict:
    """Record terminal executor outcome: SUCCEEDED or FAILED."""
    if outcome not in {"SUCCEEDED", "FAILED"}:
        raise ValueError("outcome: SUCCEEDED or FAILED required")
    dispatch = envelope["dispatch"]
    if dispatch["status"] not in TRANSITIONS or outcome not in TRANSITIONS[dispatch["status"]]:
        raise ValueError(f"transition to {outcome} not allowed from {dispatch['status']}")
    now = now_utc or utc_now_iso()
    dispatch["status"] = outcome
    dispatch["finished_at_utc"] = now
    validate_envelope(envelope)
    return envelope


# --------------------------------------------------------------------------
# Durable append-only journal
# --------------------------------------------------------------------------

def _journal_locked(function):
    """Serialize journal read/modify/write transitions across processes."""
    @wraps(function)
    def wrapped(journal_path, *args, **kwargs):
        path = Path(journal_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lock_key = hashlib.sha256(os.fsencode(str(path.resolve()))).hexdigest()
        lock_path = Path(tempfile.gettempdir()) / f"genesis-intent-envelope-{lock_key}.lock"
        fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            return function(journal_path, *args, **kwargs)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
    return wrapped


def append_event(journal_path: str | Path, event: dict) -> None:
    """Append durably without turning a torn tail into middle-file corruption.

    A complete JSON tail without its final newline is terminated safely.
    An incomplete tail is preserved byte-for-byte and blocks further writes.
    """
    if not isinstance(event, dict) or event.get("event") not in JOURNAL_EVENT_NAMES:
        raise ValueError(f"journal event: unknown or missing event name ({JOURNAL_EVENT_NAMES})")
    line = canonical_bytes(event) + b"\n"
    path = Path(journal_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        existing = path.read_bytes()
        if existing and not existing.endswith(b"\n"):
            tail = existing.rsplit(b"\n", 1)[-1]
            try:
                tail_event = json.loads(tail.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError(
                    "journal has an incomplete torn tail; append refused to preserve evidence"
                ) from exc
            if not isinstance(tail_event, dict) or tail_event.get("event") not in JOURNAL_EVENT_NAMES:
                raise ValueError(
                    "journal has an invalid unterminated record; append refused to preserve evidence"
                )
            fd = os.open(path, os.O_WRONLY | os.O_APPEND)
            try:
                if os.write(fd, b"\n") != 1:
                    raise OSError("short write while terminating complete journal record")
                os.fsync(fd)
            finally:
                os.close(fd)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        remaining = memoryview(line)
        while remaining:
            written = os.write(fd, remaining)
            if written <= 0:
                raise OSError("journal append made no forward progress")
            remaining = remaining[written:]
        os.fsync(fd)
    finally:
        os.close(fd)
    dir_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def load_events(journal_path: str | Path) -> tuple[list, bool]:
    """Load journal events.

    A torn tail line (truncated by a hard kill) is discarded and reported via
    the returned flag; a corrupt line in the middle of the file is a hard
    ValueError.  Returns (events, torn_tail_seen).
    """
    path = Path(journal_path)
    if not path.exists():
        return [], False
    raw = path.read_bytes()
    if not raw:
        return [], False
    lines = raw.split(b"\n")
    torn_tail = False
    if lines and lines[-1] != b"":
        # file does not end with a newline: the tail may be torn
        tail = lines.pop()
        try:
            json.loads(tail.decode("utf-8"))
        except Exception:
            torn_tail = True  # unparseable tail: discard
        else:
            lines.append(tail)  # complete JSON record without trailing newline: accept
    events = []
    for i, line in enumerate(lines):
        if not line:
            continue
        try:
            event = json.loads(line.decode("utf-8"))
        except Exception as exc:
            raise ValueError(f"journal line {i}: corrupt record in the middle of the file") from exc
        if not isinstance(event, dict) or event.get("event") not in JOURNAL_EVENT_NAMES:
            raise ValueError(f"journal line {i}: unknown event record")
        events.append(event)
    return events, torn_tail

def _validate_event_stream(events: list) -> None:
    """Validate event schemas, immutable attempt identity, and lifecycle transitions.

    Syntactically valid JSONL is not proof of a valid execution history.
    State-changing and recovery paths reject forged, reordered, duplicated,
    or cross-attempt lifecycle records before trusting any terminal outcome.
    """
    states: dict[str, str] = {}
    identities: dict[str, tuple[str, int]] = {}
    latest_by_key: dict[str, tuple[int, str]] = {}
    accepted_evidence: dict[str, tuple[str, str, int]] = {}
    dispatch_at: dict[str, datetime] = {}
    lease_deadline_by_env: dict[str, datetime] = {}

    def required_text(event: dict, field: str, index: int) -> str:
        value = event.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"journal event {index}: {field} must be a non-empty string")
        return value

    for index, event in enumerate(events, 1):
        name = event["event"]
        eid = required_text(event, "envelope_id", index)
        key = required_text(event, "idempotency_key", index)
        attempt = event.get("attempt")
        if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 1:
            raise ValueError(f"journal event {index}: attempt must be a positive integer")
        try:
            _parse_utc(required_text(event, "at_utc", index))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"journal event {index}: at_utc must be valid UTC ISO-8601") from exc

        identity = (key, attempt)
        if eid in identities and identities[eid] != identity:
            raise ValueError(f"journal event {index}: envelope identity changed across events")
        identities[eid] = identity
        state = states.get(eid)

        if name == "DISPATCH_INTENT":
            if state is not None:
                raise ValueError(f"journal event {index}: duplicate DISPATCH_INTENT for envelope")
            previous = latest_by_key.get(key)
            if previous is None:
                if attempt != 1:
                    raise ValueError(f"journal event {index}: first attempt for an idempotency key must be 1")
            else:
                previous_attempt, previous_state = previous
                if previous_state not in {"FAILED", "UNKNOWN"}:
                    raise ValueError(f"journal event {index}: retry is invalid after {previous_state}")
                if attempt != previous_attempt + 1:
                    raise ValueError(f"journal event {index}: attempt must increment exactly once")
            required_text(event, "intent_ref", index)
            digest = required_text(event, "payload_digest", index)
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError(f"journal event {index}: payload_digest must be lowercase SHA-256")
            required_text(event, "payload_producer", index)
            dispatch_at[eid] = _parse_utc(event["at_utc"])
            executor = event.get("executor")
            if not isinstance(executor, dict):
                raise ValueError(f"journal event {index}: executor must be a non-empty object")
            states[eid] = "DISPATCH_INTENT"
            latest_by_key[key] = (attempt, "DISPATCH_INTENT")
            continue

        if state is None:
            raise ValueError(f"journal event {index}: {name} has no preceding DISPATCH_INTENT")

        if name == "NOT_EXECUTED_EVIDENCE":
            if state not in {"DISPATCH_INTENT", "STARTED"}:
                raise ValueError(f"journal event {index}: evidence is invalid after {state}")
            evidence = event.get("evidence")
            try:
                _evidence_selfcheck(evidence, key, _payload_producer(events[:index-1], key))
                checked_at = _parse_utc(evidence["probe"]["checked_at_utc"])
                recorded_at = _parse_utc(event["at_utc"])
                earliest_valid_check = lease_deadline_by_env.get(eid, dispatch_at[eid])
                if checked_at < earliest_valid_check:
                    raise ValueError("NOT_EXECUTED evidence predates the dispatch/lease expiry boundary")
                if checked_at > recorded_at:
                    raise ValueError("NOT_EXECUTED evidence is dated after its journal record")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"journal event {index}: invalid NOT_EXECUTED evidence") from exc
            evidence_id = required_text(event, "evidence_id", index)
            if evidence.get("evidence_id") != evidence_id:
                raise ValueError(f"journal event {index}: evidence_id does not match evidence record")
            if evidence_id in accepted_evidence:
                raise ValueError(f"journal event {index}: duplicate evidence_id")
            accepted_evidence[evidence_id] = (eid, key, attempt)
        elif name == "STARTED":
            if state != "DISPATCH_INTENT":
                raise ValueError(f"journal event {index}: STARTED is invalid after {state}")
            try:
                started_at = _parse_utc(required_text(event, "at_utc", index))
                lease_deadline = _parse_utc(required_text(event, "lease_deadline_utc", index))
                if started_at < dispatch_at[eid]:
                    raise ValueError("STARTED predates its durable DISPATCH_INTENT")
                if lease_deadline < started_at:
                    raise ValueError("lease_deadline_utc predates STARTED")
                lease_deadline_by_env[eid] = lease_deadline
            except (TypeError, ValueError) as exc:
                raise ValueError(f"journal event {index}: invalid STARTED timing: {exc}") from exc
            states[eid] = "STARTED"
            latest_by_key[key] = (attempt, "STARTED")
        elif name == "FINISHED":
            if state != "STARTED":
                raise ValueError(f"journal event {index}: FINISHED is invalid after {state}")
            if event.get("outcome") not in {"SUCCEEDED", "FAILED"}:
                raise ValueError(f"journal event {index}: FINISHED outcome must be SUCCEEDED or FAILED")
            states[eid] = event["outcome"]
            latest_by_key[key] = (attempt, event["outcome"])
        elif name == "UNKNOWN_MARKED":
            if state not in {"DISPATCH_INTENT", "STARTED"}:
                raise ValueError(f"journal event {index}: UNKNOWN_MARKED is invalid after {state}")
            evidence_id = required_text(event, "evidence_id", index)
            if accepted_evidence.get(evidence_id) != (eid, key, attempt):
                raise ValueError(f"journal event {index}: UNKNOWN_MARKED lacks preceding bound evidence")
            states[eid] = "UNKNOWN"
            latest_by_key[key] = (attempt, "UNKNOWN")
        elif name == "CANCELLED":
            if state not in {"DISPATCH_INTENT", "STARTED"}:
                raise ValueError(f"journal event {index}: CANCELLED is invalid after {state}")
            states[eid] = "CANCELLED"
            latest_by_key[key] = (attempt, "CANCELLED")


def _load_events_strict(journal_path: str | Path) -> list:
    """Load and validate a journal before state-changing or recovery decisions."""
    events, torn_tail = load_events(journal_path)
    if torn_tail:
        raise ValueError("journal has an incomplete torn tail; recovery and lifecycle operations are blocked")
    _validate_event_stream(events)
    return events


# --------------------------------------------------------------------------
# Durable dispatch operations
# --------------------------------------------------------------------------

def _envelope_state_from_events(events: list, envelope_id: str) -> str | None:
    """Replay events of one envelope into its current dispatch status."""
    state = None
    for ev in events:
        if ev.get("envelope_id") != envelope_id:
            continue
        name = ev["event"]
        if name == "DISPATCH_INTENT":
            state = "DISPATCH_INTENT"
        elif name == "STARTED":
            state = "STARTED"
        elif name == "FINISHED":
            state = ev.get("outcome") if ev.get("outcome") in {"SUCCEEDED", "FAILED"} else "UNKNOWN"
        elif name in {"UNKNOWN_MARKED", "CANCELLED"}:
            state = "UNKNOWN" if name == "UNKNOWN_MARKED" else "CANCELLED"
    return state

def _assert_envelope_matches_dispatch(events: list, envelope: dict) -> None:
    """Reject lifecycle calls whose envelope identity differs from durable intent."""
    matches = [
        ev for ev in events
        if ev.get("event") == "DISPATCH_INTENT"
        and ev.get("envelope_id") == envelope["envelope_id"]
    ]
    if len(matches) != 1:
        raise ValueError("envelope must have exactly one durable DISPATCH_INTENT")
    intent = matches[0]
    if (intent.get("idempotency_key"), intent.get("attempt")) != (
        envelope["idempotency_key"], envelope["attempt"]
    ):
        raise ValueError("envelope identity differs from durable DISPATCH_INTENT")




@_journal_locked
def dispatch_durable(journal_path: str | Path, envelope: dict) -> dict:
    """Durably record the intent to dispatch (BEFORE spawning any executor).

    Deduplicates by idempotency_key:
    - DISPATCH_INTENT / STARTED -> DEDUP (no append);
    - an already SUCCEEDED operation -> NOOP_ALREADY_SUCCEEDED;
    - UNKNOWN without authenticated witness -> BLOCK_REDISPATCH;
    - known FAILED operation -> next attempt may be durably appended.
    """
    validate_envelope(envelope)
    events = _load_events_strict(journal_path)
    key = envelope["idempotency_key"]
    per_env = {}
    prior_attempts = []
    for ev in events:
        if ev.get("idempotency_key") != key:
            continue
        if ev.get("event") == "DISPATCH_INTENT":
            prior_attempts.append(ev["attempt"])
        per_env[ev["envelope_id"]] = _envelope_state_from_events(events, ev["envelope_id"])
    states = set(per_env.values())
    if "DISPATCH_INTENT" in states or "STARTED" in states:
        return {"action": "DEDUP", "idempotency_key": key, "active_envelope_ids": sorted(per_env)}
    if "SUCCEEDED" in states:
        return {"action": "NOOP_ALREADY_SUCCEEDED", "idempotency_key": key}
    if "CANCELLED" in states:
        return {
            "action": "BLOCK_REDISPATCH", "idempotency_key": key,
            "reason": "latest attempt was explicitly cancelled; recovery authorization is required",
        }
    if "UNKNOWN" in states:
        return {
            "action": "BLOCK_REDISPATCH", "idempotency_key": key,
            "reason": "UNKNOWN has no authenticated witness authorization; trusted identity verification required",
        }
    expected_attempt = (max(prior_attempts) + 1) if prior_attempts else 1
    if envelope["attempt"] != expected_attempt:
        raise ValueError(f"attempt must increment exactly once; expected {expected_attempt}")
    append_event(journal_path, {
        "event": "DISPATCH_INTENT",
        "idempotency_key": key,
        "envelope_id": envelope["envelope_id"],
        "attempt": envelope["attempt"],
        "at_utc": utc_now_iso(),
        "intent_ref": envelope["payload"]["intent_ref"],
        "payload_digest": envelope["payload"]["content_digest"],
        "payload_producer": envelope["payload"]["producer"]["name"],
        "executor": envelope["dispatch"]["executor"],
    })
    return {"action": "DISPATCHED", "idempotency_key": key, "envelope_id": envelope["envelope_id"]}


@_journal_locked
def started_durable(journal_path: str | Path, envelope: dict, *, lease_seconds: int = DEFAULT_LEASE_SECONDS,
                    now_utc: str | None = None) -> None:
    """Durably record STARTED (executor claimed the work; lease deadline set)."""
    validate_envelope(envelope)
    events = _load_events_strict(journal_path)
    _assert_envelope_matches_dispatch(events, envelope)
    state = _envelope_state_from_events(events, envelope["envelope_id"])
    if state != "DISPATCH_INTENT":
        raise ValueError(f"STARTED event requires durable DISPATCH_INTENT, journal state is {state!r}")
    now = now_utc or utc_now_iso()
    deadline = (_parse_utc(now) + timedelta(seconds=lease_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
    append_event(journal_path, {
        "event": "STARTED",
        "idempotency_key": envelope["idempotency_key"],
        "envelope_id": envelope["envelope_id"],
        "attempt": envelope["attempt"],
        "at_utc": now,
        "lease_deadline_utc": deadline,
    })


@_journal_locked
def finished_durable(journal_path: str | Path, envelope: dict, outcome: str) -> None:
    """Durably record terminal outcome SUCCEEDED / FAILED."""
    if outcome not in {"SUCCEEDED", "FAILED"}:
        raise ValueError("outcome: SUCCEEDED or FAILED required")
    validate_envelope(envelope)
    events = _load_events_strict(journal_path)
    _assert_envelope_matches_dispatch(events, envelope)
    state = _envelope_state_from_events(events, envelope["envelope_id"])
    if state != "STARTED":
        raise ValueError(f"FINISHED event requires durable STARTED, journal state is {state!r}")
    append_event(journal_path, {
        "event": "FINISHED",
        "idempotency_key": envelope["idempotency_key"],
        "envelope_id": envelope["envelope_id"],
        "attempt": envelope["attempt"],
        "at_utc": utc_now_iso(),
        "outcome": outcome,
    })


# --------------------------------------------------------------------------
# Recovery: read-only replay + decision matrix (never executes anything)
# --------------------------------------------------------------------------

def _evidence_covers_unknown_window(item: dict, events: list, envelope_id: str, now: datetime) -> bool:
    """Accept NOT_EXECUTED evidence only when its observation covers the actual unknown window.

    A pre-dispatch or pre-lease-expiry observation cannot establish that the
    dispatched operation did not execute. Future-dated observations are also
    rejected rather than being treated as proof about the present.
    """
    intent = next((event for event in events
                   if event.get("event") == "DISPATCH_INTENT"
                   and event.get("envelope_id") == envelope_id), None)
    if intent is None:
        return False
    started = next((event for event in events
                    if event.get("event") == "STARTED"
                    and event.get("envelope_id") == envelope_id), None)
    earliest = _parse_utc(started["lease_deadline_utc"]) if started else _parse_utc(intent["at_utc"])
    checked = _parse_utc(item["probe"]["checked_at_utc"])
    return earliest <= checked <= now


@_journal_locked
def recover(
    journal_path: str | Path,
    *,
    now_utc: str | None = None,
    evidence: list | None = None,
    key_registry: dict | None = None,
) -> list[dict]:
    """Replay the journal and return one decision per idempotency_key.

    Earlier UNKNOWN attempts remain in the audit history. A known FAILED latest
    attempt is retryable. An unresolved attempt remains blocked unless a trusted
    identity mechanism authenticates the NOT_EXECUTED witness.

    Trusted identity verification is integrated via ``signed_evidence_v01``
    (GENESIS/evidence): each item of ``evidence`` may be either a bare legacy
    core (structurally checked; never authorizes) or a full signed-evidence/1
    document ``{"schema": ..., "evidence": {...}, "signature": {...}}``.
    A document is authenticated against ``key_registry`` — the operator-supplied
    trust roots (Ed25519 public keys; never taken from the evidence itself) —
    through ``authorize_redispatch``. Only an Ed25519-VERIFIED verdict from an
    authorized witness unlocks ALLOW_REDISPATCH: the verifier holds no secret of
    the witness, so independence is cryptographic (criterion law, art. 6).
    A transitional HMAC-VERIFIED verdict does NOT unlock re-dispatch: the
    verifier shares the witness secret there, independence is unproven
    (polimat-hub #118 verdict). ``key_registry=None`` keeps the fail-closed
    behaviour of the un-integrated module.
    """
    now = _parse_utc(now_utc or utc_now_iso())
    recovery_at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    events = _load_events_strict(journal_path)
    per_env: dict[str, dict] = {}
    latest_by_key: dict[str, str] = {}
    for ev in events:
        eid = ev["envelope_id"]
        key = ev.get("idempotency_key") or "?"
        per_env.setdefault(eid, {"key": key, "state": None,
                                 "lease_deadline": None, "attempt": 1})
        if ev.get("attempt"):
            per_env[eid]["attempt"] = ev["attempt"]
        if ev["event"] == "STARTED":
            per_env[eid]["lease_deadline"] = ev.get("lease_deadline_utc")
        if ev["event"] == "DISPATCH_INTENT":
            latest_by_key[key] = eid
        per_env[eid]["state"] = _envelope_state_from_events(events, eid)

    by_key: dict[str, list[str]] = {}
    for eid, info in per_env.items():
        by_key.setdefault(info["key"], []).append(eid)

    decisions = []
    for key, env_ids in sorted(by_key.items()):
        states = {per_env[e]["state"] for e in env_ids}
        latest_id = latest_by_key.get(key, env_ids[-1])
        latest_state = per_env[latest_id]["state"]
        if "SUCCEEDED" in states:
            decisions.append({
                "idempotency_key": key, "state": "SUCCEEDED", "action": "NOOP",
                "reason": "operation already succeeded", "envelope_ids": env_ids,
            })
            continue

        # A live lease on any attempt is authoritative even if history is odd.
        lease_live = any(
            per_env[eid]["state"] == "STARTED"
            and per_env[eid]["lease_deadline"]
            and _parse_utc(per_env[eid]["lease_deadline"]) > now
            for eid in env_ids
        )
        if lease_live:
            decisions.append({
                "idempotency_key": key, "state": "IN_FLIGHT",
                "action": "BLOCK_REDISPATCH",
                "reason": "lease_active: executor may still be running",
                "envelope_ids": env_ids,
            })
            continue

        if latest_state == "CANCELLED":
            decisions.append({
                "idempotency_key": key, "state": "CANCELLED",
                "action": "BLOCK_REDISPATCH", "reason": "latest attempt was explicitly cancelled",
                "envelope_ids": env_ids,
            })
            continue
        if latest_state == "FAILED":
            decisions.append({
                "idempotency_key": key, "state": "FAILED",
                "action": "ALLOW_REDISPATCH",
                "reason": "latest attempt failed; effect is known and no artifact was accepted",
                "envelope_ids": env_ids,
            })
            continue

        # The latest attempt is unresolved: DISPATCH_INTENT without STARTED,
        # STARTED with an expired lease, or UNKNOWN_MARKED.
        decision = {
            "idempotency_key": key, "state": "UNKNOWN_WINDOW",
            "action": "BLOCK_REDISPATCH",
            "reason": "unknown effect: independent NOT_EXECUTED evidence required",
            "envelope_ids": env_ids,
        }
        producer_name = _payload_producer(events, key)
        accepted = None
        accepted_document = None
        for item in evidence or []:
            # Подписанный документ signed-evidence/1 или голое легаси-ядро.
            if (isinstance(item, dict) and item.get("schema") == "signed-evidence/1"
                    and isinstance(item.get("evidence"), dict)):
                core = item["evidence"]
            else:
                core = item
            try:
                _evidence_selfcheck(core, key, producer_name)
                if not _evidence_covers_unknown_window(core, events, latest_id, now):
                    continue
            except (KeyError, TypeError, ValueError):
                continue
            accepted = core
            accepted_document = item if item is not core else None
            break
        if accepted is not None:
            if accepted_document is None:
                # Голое легаси-ядро: структурно и временно валидно, но подписи
                # нет — доверять нельзя (исходное поведение, fail-closed).
                decision["reason"] = (
                    "NOT_EXECUTED declaration is structurally and temporally valid, "
                    "but unsigned; a signed-evidence/1 document is required"
                )
                decision["unverified_evidence_id"] = accepted.get("evidence_id")
            else:
                try:
                    import signed_evidence_v01 as _se  # GENESIS/evidence; stdlib-only
                except ImportError:  # запуск из корня репозитория
                    import sys as _sys
                    from pathlib import Path as _P
                    _sys.path.insert(0, str(_P(__file__).resolve().parent
                                            / "GENESIS" / "evidence"))
                    import signed_evidence_v01 as _se

                verified = _se.authorize_redispatch(
                    accepted_document, key_registry,
                    target_key=key, payload_producer=producer_name)
                decision["evidence_verification"] = {
                    k: verified.get(k) for k in
                    ("verdict", "alg", "transitional", "witness_id", "key_id", "reason")
                }
                if verified.get("verdict") == _se.VERDICT_VERIFIED and not verified.get("transitional"):
                    decision["action"] = "ALLOW_REDISPATCH"
                    decision["reason"] = (
                        "NOT_EXECUTED witness authenticated by Ed25519 signature "
                        f"({verified.get('witness_id')}); verifier holds no witness secret "
                        "(criterion law art.6)"
                    )
                    decision["witness_id"] = verified.get("witness_id")
                elif verified.get("verdict") == _se.VERDICT_VERIFIED:
                    decision["reason"] = (
                        "signature valid but registry is transitional HMAC: verifier "
                        "shares the witness secret, independence unproven (#118); "
                        "switch the key registry to Ed25519"
                    )
                    decision["unverified_evidence_id"] = accepted.get("evidence_id")
                else:
                    decision["reason"] = (
                        "signed NOT_EXECUTED evidence rejected: "
                        + str(verified.get("reason"))
                    )
                    decision["unverified_evidence_id"] = accepted.get("evidence_id")
        decisions.append(decision)
    return decisions


def _payload_producer(events: list, key: str) -> str:
    """Producer name of the payload, taken from the durable DISPATCH_INTENT record.

    Falls back to the executor worker field; if neither exists, an impossible
    sentinel is returned so that evidence independence cannot be falsely
    satisfied.
    """
    for ev in events:
        if ev.get("idempotency_key") == key and ev.get("event") == "DISPATCH_INTENT":
            if ev.get("payload_producer"):
                return ev["payload_producer"]
            executor = ev.get("executor") or {}
            if executor.get("worker"):
                return executor["worker"]
    return "\x00no-producer-recorded"


# Convenience: validate evidence against a full payload when the caller has it.
def recover_with_payload(journal_path: str | Path, payload: dict, *, now_utc: str | None = None,
                         evidence: list | None = None) -> list[dict]:
    """recover() with payload-bound evidence validation (preferred when payload available)."""
    _load_asset_contract().validate_asset(payload)
    key = idempotency_key(payload)
    for item in evidence or []:
        validate_evidence(item, payload)
    decisions = recover(journal_path, now_utc=now_utc, evidence=evidence)
    return [d for d in decisions if d["idempotency_key"] == key]
