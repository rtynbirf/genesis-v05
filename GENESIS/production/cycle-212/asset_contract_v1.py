#!/usr/bin/env python3
"""GENESIS Unified Production Asset Contract v1.

Single mandatory contract for every production object from Project Charter to
final video frame. Separates EXECUTION state from ACCEPTANCE state:

- execution: READY | NEEDS_INPUT | NEEDS_REVIEW | FAILED
- acceptance: PENDING | PASSED | REJECTED | WAIVED

WAIVED is allowed only with a documented reason and a named authority; it is
never an automatic PASS. The producer of an asset is never its only judge:
qa_status must come from an independent check, never from the producer itself.

This module intentionally has no external dependencies and no I/O side
effects, so it can be used by Runtime, workers, QA and the final gate.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any

ASSET_CONTRACT_VERSION = "1.0"

EXECUTION_STATUSES = {"READY", "NEEDS_INPUT", "NEEDS_REVIEW", "FAILED"}
ACCEPTANCE_STATUSES = {"PENDING", "PASSED", "REJECTED", "WAIVED"}

ASSET_TYPES = {
    "intent",
    "project_charter",
    "creative_plan",
    "story",
    "breakdown",
    "shotlist",
    "visual_style",
    "audio_plan",
    "media_video",
    "media_audio",
    "edit_decision_list",
    "qa_report",
    "master_manifest",
    "release_package",
}

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

REQUIRED_FIELDS = {
    "asset_id",
    "asset_type",
    "schema_version",
    "intent_ref",
    "creative_requirements",
    "inputs",
    "dependencies",
    "producer",
    "content_digest",
    "provenance",
    "execution_status",
    "qa_status",
    "evidence",
    "content",
}


def canonical_bytes(value: Any) -> bytes:
    """Deterministic JSON bytes for hashing (no whitespace, sorted keys)."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def compute_digest(content: Any) -> str:
    """SHA-256 of the canonical form of *content*."""
    return hashlib.sha256(canonical_bytes(content)).hexdigest()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _non_empty_str(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: non-empty string required")


def make_asset(
    asset_id: str,
    asset_type: str,
    intent_ref: str,
    producer: dict,
    content: Any,
    execution_status: str = "READY",
    creative_requirements: list | None = None,
    inputs: list | None = None,
    dependencies: list | None = None,
    provenance_extra: dict | None = None,
    evidence: list | None = None,
    qa_status: str = "PENDING",
) -> dict:
    """Build a contract-valid asset dict; digest is computed from *content*."""
    provenance = {"created_at_utc": utc_now_iso(), "creator": producer.get("name", ""), "attestations": []}
    if provenance_extra:
        provenance.update(provenance_extra)
    asset = {
        "asset_id": asset_id,
        "asset_type": asset_type,
        "schema_version": ASSET_CONTRACT_VERSION,
        "intent_ref": intent_ref,
        "creative_requirements": list(creative_requirements or []),
        "inputs": list(inputs or []),
        "dependencies": list(dependencies or []),
        "producer": {
            "name": producer.get("name", ""),
            "version": producer.get("version", ""),
            "reproducibility": producer.get("reproducibility", "deterministic"),
            "params": producer.get("params", {}),
        },
        "content_digest": compute_digest(content),
        "provenance": provenance,
        "execution_status": execution_status,
        "qa_status": qa_status,
        "evidence": list(evidence or []),
        "content": content,
    }
    validate_asset(asset)
    return asset


def validate_asset(asset: Any) -> None:
    """Strict validation. Raises ValueError on any contract violation."""
    if not isinstance(asset, dict):
        raise ValueError("asset must be a JSON object")
    missing = REQUIRED_FIELDS - set(asset)
    if missing:
        raise ValueError(f"asset: missing required fields: {sorted(missing)}")
    extra = set(asset) - REQUIRED_FIELDS - {"qa_report_ref", "waiver"}
    if extra:
        raise ValueError(f"asset: unknown fields: {sorted(extra)}")

    _non_empty_str(asset["asset_id"], "asset_id")
    if asset["asset_type"] not in ASSET_TYPES:
        raise ValueError(f"asset_type: unsupported type {asset['asset_type']!r}")
    if asset["schema_version"] != ASSET_CONTRACT_VERSION:
        raise ValueError(f"schema_version: expected {ASSET_CONTRACT_VERSION}")
    _non_empty_str(asset["intent_ref"], "intent_ref")

    if not isinstance(asset["creative_requirements"], list) or any(
        not isinstance(x, str) or not x.strip() for x in asset["creative_requirements"]
    ):
        raise ValueError("creative_requirements: string array required")
    for field in ("inputs", "dependencies"):
        value = asset[field]
        if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
            raise ValueError(f"{field}: string array required")
        if len(set(value)) != len(value):
            raise ValueError(f"{field}: duplicate values")

    producer = asset["producer"]
    if not isinstance(producer, dict) or set(producer) - {"name", "version", "reproducibility", "params"}:
        raise ValueError("producer: invalid structure")
    _non_empty_str(producer.get("name"), "producer.name")
    _non_empty_str(producer.get("version"), "producer.version")
    if producer.get("reproducibility") not in {"deterministic", "process_documented"}:
        raise ValueError("producer.reproducibility: deterministic or process_documented required")

    if not isinstance(asset["content_digest"], str) or not _SHA256_RE.fullmatch(asset["content_digest"]):
        raise ValueError("content_digest: lowercase SHA-256 required")
    # The digest is meaningful only if the content is present and always checked.
    # Do not limit verification to dict/list: scalar JSON payloads must be bound too.
    if compute_digest(asset["content"]) != asset["content_digest"]:
        raise ValueError("content_digest does not match content")

    prov = asset["provenance"]
    if not isinstance(prov, dict) or set(prov) - {
        "created_at_utc", "creator", "attestations", "run_id", "parent_assets", "notes"
    }:
        raise ValueError("provenance: invalid structure")
    _non_empty_str(prov.get("created_at_utc"), "provenance.created_at_utc")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", prov["created_at_utc"]):
        raise ValueError("provenance.created_at_utc: UTC ISO-8601 required")
    try:
        datetime.strptime(prov["created_at_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError("provenance.created_at_utc: invalid calendar date/time") from exc
    if not isinstance(prov.get("attestations"), list):
        raise ValueError("provenance.attestations: array required")

    if asset["execution_status"] not in EXECUTION_STATUSES:
        raise ValueError(f"execution_status: must be one of {sorted(EXECUTION_STATUSES)}")
    if asset["qa_status"] not in ACCEPTANCE_STATUSES:
        raise ValueError(f"qa_status: must be one of {sorted(ACCEPTANCE_STATUSES)}")

    if asset["qa_status"] == "WAIVED":
        waiver = asset.get("waiver")
        if not isinstance(waiver, dict) or set(waiver) != {"reason", "authority"}:
            raise ValueError("WAIVED requires waiver with documented reason and named authority")
        _non_empty_str(waiver["reason"], "waiver.reason")
        _non_empty_str(waiver["authority"], "waiver.authority")

    evidence = asset["evidence"]
    if not isinstance(evidence, list):
        raise ValueError("evidence: array required")
    for i, item in enumerate(evidence):
        if not isinstance(item, dict) or set(item) - {"evidence_id", "kind", "sha256", "reference"}:
            raise ValueError(f"evidence[{i}]: invalid structure")
        _non_empty_str(item.get("evidence_id"), f"evidence[{i}].evidence_id")
        _non_empty_str(item.get("kind"), f"evidence[{i}].kind")
        if not isinstance(item.get("sha256"), str) or not _SHA256_RE.fullmatch(item["sha256"]):
            raise ValueError(f"evidence[{i}].sha256: lowercase SHA-256 required")

    if asset["execution_status"] == "FAILED" and asset["qa_status"] == "PASSED":
        raise ValueError("a FAILED asset cannot carry qa_status PASSED")


def validate_lineage(assets: list) -> None:
    """Every inputs/dependencies reference must resolve to an existing asset."""
    for asset in assets:
        validate_asset(asset)
    ids = {a["asset_id"] for a in assets}
    if len(ids) != len(assets):
        raise ValueError("lineage: duplicate asset_id values")
    for a in assets:
        for ref in a["inputs"] + a["dependencies"]:
            if ref not in ids:
                raise ValueError(f"{a['asset_id']}: lineage reference {ref!r} does not resolve")


def asset_chain_digest(assets: list) -> str:
    """Deterministic digest over contract-valid assets (order-independent)."""
    for asset in assets:
        validate_asset(asset)
    return compute_digest(sorted(
        (a["asset_id"], a["intent_ref"], a["schema_version"], a["content_digest"],
         a["execution_status"], a["qa_status"])
        for a in assets
    ))
