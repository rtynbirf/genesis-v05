#!/usr/bin/env python3
"""Externally verifiable Ed25519 checkpoints for the WTIE decision ledger."""
import base64
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from wtie_decision_ledger import verify_ledger, LedgerError


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def _crypto():
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PrivateKey, Ed25519PublicKey
        )
        from cryptography.hazmat.primitives.serialization import (
            Encoding, PrivateFormat, PublicFormat, NoEncryption
        )
    except ImportError as exc:
        raise RuntimeError(
            "Ed25519 witness requires the 'cryptography' package"
        ) from exc
    return (Ed25519PrivateKey, Ed25519PublicKey, Encoding, PrivateFormat,
            PublicFormat, NoEncryption)


def export_public_key(private_key):
    (_, _, Encoding, _, PublicFormat, _) = _crypto()
    return private_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)


def create_witness(ledger_path, private_key, *, key_id):
    """Sign a checkpoint. Store the returned witness outside the ledger."""
    if not isinstance(key_id, str) or not key_id.strip():
        raise ValueError("key_id is required")
    state = verify_ledger(ledger_path)
    if not state["valid"]:
        raise LedgerError("cannot witness an invalid ledger")
    ledger_bytes = Path(ledger_path).read_bytes() if Path(ledger_path).exists() else b""
    body = {
        "format": "WTIE-LEDGER-WITNESS",
        "version": 1,
        "key_id": key_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "record_count": state["records"],
        "chain_head": state["head_hash"],
        "ledger_sha256": hashlib.sha256(ledger_bytes).hexdigest(),
    }
    signature = private_key.sign(_canonical(body))
    return {**body, "signature_ed25519": base64.b64encode(signature).decode("ascii")}


def verify_witness(ledger_path, witness, trusted_public_key):
    """Verify signature AND exact ledger checkpoint; never trust key_id alone."""
    (_, Ed25519PublicKey, _, _, _, _) = _crypto()
    if not isinstance(witness, dict):
        return {"valid": False, "error": "INVALID_WITNESS"}
    signature_text = witness.get("signature_ed25519")
    body = {k: v for k, v in witness.items() if k != "signature_ed25519"}
    try:
        signature = base64.b64decode(signature_text, validate=True)
        Ed25519PublicKey.from_public_bytes(trusted_public_key).verify(
            signature, _canonical(body)
        )
    except Exception:
        return {"valid": False, "error": "SIGNATURE_INVALID"}
    state = verify_ledger(ledger_path)
    if not state["valid"]:
        return {"valid": False, "error": "LEDGER_INVALID",
                "ledger_error": state.get("error")}
    raw = Path(ledger_path).read_bytes() if Path(ledger_path).exists() else b""
    matches = (
        witness.get("format") == "WTIE-LEDGER-WITNESS"
        and witness.get("version") == 1
        and witness.get("record_count") == state["records"]
        and witness.get("chain_head") == state["head_hash"]
        and witness.get("ledger_sha256") == hashlib.sha256(raw).hexdigest()
    )
    if not matches:
        return {"valid": False, "error": "CHECKPOINT_MISMATCH"}
    return {"valid": True, "record_count": state["records"],
            "chain_head": state["head_hash"], "key_id": witness["key_id"]}


def write_witness(path, witness):
    """Create-only witness export; refuses to replace prior evidence."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = (_canonical(witness) + b"\n")
    with target.open("xb") as stream:
        stream.write(data)
        stream.flush()
        import os
        os.fsync(stream.fileno())
    return hashlib.sha256(data).hexdigest()
