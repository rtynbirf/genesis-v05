#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS evaluator attestations using externally managed HMAC-SHA256 keys.

This authenticates possession of a trusted shared secret. It is not a public-key
signature and does not protect against compromise of the evaluator or key store.
Keys must be injected by the deployment environment, never committed here.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from typing import Any

SCHEMA = "GENESIS-EVALUATOR-ATTESTATION-1"
_KEY_ID = re.compile(r"^[A-Za-z0-9._-]{1,128}$")


class AttestationError(ValueError):
    """Evaluator attestation is malformed or cannot be trusted."""


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise AttestationError("attestation payload must be canonical JSON data") from exc


def _key_bytes(key: bytes) -> bytes:
    if not isinstance(key, bytes) or len(key) < 32:
        raise AttestationError("HMAC key must contain at least 32 bytes")
    return key


def build_payload(*, evaluator_id: str, evaluator_version: str,
                  artifact_sha256: str, evidence_sha256: list[str]) -> dict:
    if not isinstance(evaluator_id, str) or not evaluator_id.strip():
        raise AttestationError("evaluator_id is required")
    if not isinstance(evaluator_version, str) or not evaluator_version.strip():
        raise AttestationError("evaluator_version is required")
    hashes = sorted(evidence_sha256)
    if not hashes or any(
        not isinstance(item, str) or not re.fullmatch(r"[0-9a-f]{64}", item)
        for item in hashes
    ):
        raise AttestationError("one or more valid evidence SHA-256 digests are required")
    if not isinstance(artifact_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", artifact_sha256):
        raise AttestationError("artifact_sha256 must be a lowercase SHA-256 digest")
    return {
        "schema": SCHEMA,
        "evaluator_id": evaluator_id,
        "evaluator_version": evaluator_version,
        "artifact_sha256": artifact_sha256,
        "evidence_sha256": hashes,
    }


def sign_attestation(*, key_id: str, key: bytes, evaluator_id: str,
                     evaluator_version: str, artifact_sha256: str,
                     evidence_sha256: list[str]) -> dict:
    if not isinstance(key_id, str) or not _KEY_ID.fullmatch(key_id):
        raise AttestationError("key_id is invalid")
    payload = build_payload(
        evaluator_id=evaluator_id, evaluator_version=evaluator_version,
        artifact_sha256=artifact_sha256, evidence_sha256=evidence_sha256,
    )
    signature = hmac.new(_key_bytes(key), _canonical(payload), hashlib.sha256).hexdigest()
    return {"payload": payload, "key_id": key_id, "algorithm": "HMAC-SHA256",
            "signature": signature}


def verify_attestation(attestation: dict, *, trusted_keys: dict[str, bytes],
                       expected_evaluator_id: str, expected_evaluator_version: str,
                       expected_artifact_sha256: str,
                       expected_evidence_sha256: list[str]) -> bool:
    if not isinstance(attestation, dict) or set(attestation) != {
        "payload", "key_id", "algorithm", "signature"
    }:
        raise AttestationError("attestation envelope is malformed")
    key_id = attestation["key_id"]
    if not isinstance(key_id, str) or not _KEY_ID.fullmatch(key_id):
        raise AttestationError("attestation key_id is invalid")
    if attestation["algorithm"] != "HMAC-SHA256":
        raise AttestationError("unsupported attestation algorithm")
    if not isinstance(attestation["signature"], str) or not re.fullmatch(
        r"[0-9a-f]{64}", attestation["signature"]
    ):
        raise AttestationError("attestation signature is malformed")
    if not isinstance(trusted_keys, dict) or key_id not in trusted_keys:
        raise AttestationError("attestation key_id is not trusted")
    payload = build_payload(
        evaluator_id=expected_evaluator_id,
        evaluator_version=expected_evaluator_version,
        artifact_sha256=expected_artifact_sha256,
        evidence_sha256=expected_evidence_sha256,
    )
    if attestation["payload"] != payload:
        raise AttestationError("attestation does not bind the expected evaluator and artifacts")
    expected = hmac.new(
        _key_bytes(trusted_keys[key_id]), _canonical(payload), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected, attestation["signature"]):
        raise AttestationError("attestation signature verification failed")
    return True
