#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.1 — multidimensional preference evidence.

An evidence/decision boundary, not a learned aesthetic model. It keeps quality
dimensions separate, binds results to immutable artifact bytes, requires an
evaluator distinct from the producer, and fails closed on missing evidence.
stdlib only.
"""
from __future__ import annotations
import hashlib, json, math, re
from typing import Any

SCHEMA = "GENESIS-QUALITY-EVIDENCE-1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

class QualityEvidenceError(ValueError):
    """Quality policy or evidence violates its contract."""

def _score(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise QualityEvidenceError(f"{label} must be a finite number in [0, 1]")
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise QualityEvidenceError(f"{label} must be a finite number in [0, 1]")
    return float(value)

def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise QualityEvidenceError(f"{label} must be a lowercase SHA-256 digest")
    return value

def canonical_digest(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()

def assess_quality(*, artifact_sha256: str, producer_id: str,
                   evaluator_id: str, evaluator_version: str,
                   measurements: list[dict], policy: dict) -> dict:
    """Validate independent dimension evidence; never collapse to one score.

    Each measurement contains dimension, score, evidence_sha256, method and
    positive sample_count. The runtime worker derives evidence_sha256 from a
    content-verified qa-evidence artifact. The descriptor's producer field is
    caller-supplied provenance metadata, not cryptographic evaluator attestation.
    Policy maps required dimension names to minimums.
    Missing dimensions yield UNKNOWN; any below-threshold dimension yields FAIL.
    """
    artifact_sha256 = _sha(artifact_sha256, "artifact_sha256")
    if not isinstance(producer_id, str) or not producer_id.strip():
        raise QualityEvidenceError("producer_id is required")
    if not isinstance(evaluator_id, str) or not evaluator_id.strip():
        raise QualityEvidenceError("evaluator_id is required")
    if evaluator_id == producer_id:
        raise QualityEvidenceError("quality evaluator must be independent of producer")
    if not isinstance(evaluator_version, str) or not evaluator_version.strip():
        raise QualityEvidenceError("evaluator_version is required")
    if not isinstance(policy, dict) or not policy:
        raise QualityEvidenceError("policy must declare at least one dimension")
    thresholds = {}
    for name, threshold in policy.items():
        if not isinstance(name, str) or not name.strip():
            raise QualityEvidenceError("policy dimension names must be non-empty strings")
        thresholds[name] = _score(threshold, f"policy[{name!r}]")
    if not isinstance(measurements, list):
        raise QualityEvidenceError("measurements must be a list")
    observed = {}
    for index, item in enumerate(measurements):
        if not isinstance(item, dict):
            raise QualityEvidenceError(f"measurements[{index}] must be an object")
        name = item.get("dimension")
        if name not in thresholds:
            raise QualityEvidenceError(f"undeclared quality dimension: {name!r}")
        if name in observed:
            raise QualityEvidenceError(f"duplicate quality dimension: {name!r}")
        score = _score(item.get("score"), f"measurements[{index}].score")
        evidence_sha = _sha(item.get("evidence_sha256"),
                            f"measurements[{index}].evidence_sha256")
        method, count = item.get("method"), item.get("sample_count")
        if not isinstance(method, str) or not method.strip():
            raise QualityEvidenceError(f"measurements[{index}].method is required")
        if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
            raise QualityEvidenceError(f"measurements[{index}].sample_count must be positive")
        observed[name] = {"score": score, "threshold": thresholds[name],
                          "passed": score >= thresholds[name],
                          "evidence_sha256": evidence_sha, "method": method,
                          "sample_count": count}
    missing = sorted(set(thresholds) - set(observed))
    failures = sorted(name for name, item in observed.items() if not item["passed"])
    status = "UNKNOWN" if missing else ("FAIL" if failures else "PASS")
    report = {"schema": SCHEMA, "status": status,
              "artifact_sha256": artifact_sha256, "producer_id": producer_id,
              "evaluator": {"id": evaluator_id, "version": evaluator_version},
              "evaluator_identity_assurance": "DECLARED_NOT_CRYPTOGRAPHICALLY_ATTESTED",
              "evidence_provenance_assurance": "DESCRIPTOR_CLAIM_CONTENT_INTEGRITY_VERIFIED",
              "dimensions": observed, "missing_dimensions": missing,
              "failed_dimensions": failures, "policy": dict(sorted(thresholds.items()))}
    report["report_sha256"] = canonical_digest(report)
    return report

def pareto_dominates(left: dict, right: dict) -> bool:
    """True iff left is no worse on every dimension and better on at least one."""
    if not isinstance(left, dict) or not isinstance(right, dict):
        raise QualityEvidenceError("Pareto candidates must be objects")
    if set(left) != set(right) or not left:
        raise QualityEvidenceError("Pareto candidates need identical non-empty dimensions")
    a = {key: _score(value, f"left[{key!r}]") for key, value in left.items()}
    b = {key: _score(value, f"right[{key!r}]") for key, value in right.items()}
    return all(a[key] >= b[key] for key in a) and any(a[key] > b[key] for key in a)

def pareto_front(candidates: list[dict]) -> list[dict]:
    """Return non-dominated candidates, preserving input order and identity."""
    if not isinstance(candidates, list) or not candidates:
        raise QualityEvidenceError("candidates must be a non-empty list")
    for item in candidates:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise QualityEvidenceError("each candidate requires a string id")
        if not isinstance(item.get("scores"), dict):
            raise QualityEvidenceError("each candidate requires dimension scores")
    dimensions = set(candidates[0]["scores"])
    if not dimensions:
        raise QualityEvidenceError("candidate scores must not be empty")
    for item in candidates:
        if set(item["scores"]) != dimensions:
            raise QualityEvidenceError("all candidates must use identical dimensions")
        for key, value in item["scores"].items():
            _score(value, f"{item['id']}.scores[{key!r}]")
    return [candidate for candidate in candidates if not any(
        other is not candidate and pareto_dominates(other["scores"], candidate["scores"])
        for other in candidates)]


class QualityEvidenceWorker:
    """Validate stored bytes and declared provenance for one artifact.

    The content store proves byte integrity, not the real-world identity of the
    process that created a descriptor. Evaluator identity remains an explicit,
    unauthenticated claim until a signed provenance mechanism is implemented.
    """
    def __init__(self, store, *, trusted_evaluator_keys=None):
        self.store = store
        self.trusted_evaluator_keys = dict(trusted_evaluator_keys or {})

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("quality evidence input must be an object")
        descriptor = inputs.get("artifact")
        path = self.store.resolve(descriptor)
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        actual_sha = digest.hexdigest()
        if actual_sha != descriptor.get("sha256"):
            raise QualityEvidenceError("stored artifact digest does not match descriptor")
        evaluator_id = inputs.get("evaluator_id")
        if evaluator_id == descriptor.get("producer"):
            raise QualityEvidenceError("quality evaluator must be independent of producer")
        measurements = inputs.get("measurements")
        if not isinstance(measurements, list):
            raise QualityEvidenceError("measurements must be a list")
        verified_measurements = []
        for index, measurement in enumerate(measurements):
            if not isinstance(measurement, dict):
                raise QualityEvidenceError(f"measurements[{index}] must be an object")
            evidence = measurement.get("evidence")
            if not isinstance(evidence, dict):
                raise QualityEvidenceError(
                    f"measurements[{index}].evidence must be a stored binary descriptor"
                )
            if evidence.get("artifact_type") != "qa-evidence":
                raise QualityEvidenceError(
                    f"measurements[{index}].evidence must have artifact_type 'qa-evidence'"
                )
            if not isinstance(evidence.get("producer"), str) or not evidence["producer"].strip():
                raise QualityEvidenceError(
                    f"measurements[{index}].evidence producer claim is required"
                )
            if evidence.get("producer") != evaluator_id:
                raise QualityEvidenceError(
                    f"measurements[{index}].evidence producer claim must match evaluator_id"
                )
            try:
                evidence_path = self.store.resolve(evidence)
            except (OSError, TypeError, ValueError) as exc:
                raise QualityEvidenceError(
                    f"measurements[{index}].evidence failed content verification"
                ) from exc
            evidence_digest = hashlib.sha256()
            with evidence_path.open("rb") as evidence_stream:
                for chunk in iter(lambda: evidence_stream.read(1024 * 1024), b""):
                    evidence_digest.update(chunk)
            verified = dict(measurement)
            verified["evidence_sha256"] = evidence_digest.hexdigest()
            verified_measurements.append(verified)
        evidence_hashes = [
            item["evidence_sha256"] for item in verified_measurements
        ]
        attestation_assurance = "DECLARED_NOT_CRYPTOGRAPHICALLY_ATTESTED"
        if self.trusted_evaluator_keys:
            from evaluator_attestation_v01 import verify_attestation
            verify_attestation(
                inputs.get("evaluator_attestation"),
                trusted_keys=self.trusted_evaluator_keys,
                expected_evaluator_id=evaluator_id,
                expected_evaluator_version=inputs.get("evaluator_version"),
                expected_artifact_sha256=actual_sha,
                expected_evidence_sha256=evidence_hashes,
            )
            attestation_assurance = "HMAC_SHA256_TRUSTED_KEY_VERIFIED"
        report = assess_quality(
            artifact_sha256=actual_sha,
            producer_id=descriptor.get("producer"),
            evaluator_id=evaluator_id,
            evaluator_version=inputs.get("evaluator_version"),
            measurements=verified_measurements,
            policy=inputs.get("policy"),
        )
        report["evaluator_identity_assurance"] = attestation_assurance
        report["evidence_provenance_assurance"] = (
            "HMAC_SHA256_TRUSTED_KEY_VERIFIED"
            if attestation_assurance == "HMAC_SHA256_TRUSTED_KEY_VERIFIED"
            else "DESCRIPTOR_CLAIM_CONTENT_INTEGRITY_VERIFIED"
        )
        report["artifact_id"] = descriptor.get("artifact_id")
        # Hash the final externally returned report, including artifact_id.
        report.pop("report_sha256", None)
        report["report_sha256"] = canonical_digest(report)
        return {"quality_evidence": report}


def register_quality_evidence_worker(registry, store) -> str:
    """Register the preference-evidence gate in the existing worker registry."""
    registry.register("media.qa.preference", QualityEvidenceWorker(store),
                      version="multidimensional-preference-v1")
    return "multidimensional-preference-v1"
