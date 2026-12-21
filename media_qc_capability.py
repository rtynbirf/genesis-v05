"""Media QC capability: independent verification of blob artifacts (TZ phase D2 + E).

Producer != Verifier: ``core.synth_wav`` (or any future generator) produces
bytes; this capability independently hashes, signature-checks and probes the
stored blob, then binds the probe evidence to the producer's claims.

Fail-closed rules (raise ContractError -> task FAILED, descendants BLOCKED):
- blob bytes on disk must hash exactly to the artifact's content_hash;
- claimed size/duration must match the independent probe within EPS;
- ``required_media_type``, when declared in task inputs, must match the probe.
"""
from __future__ import annotations

import math
from hashlib import sha256
from pathlib import Path
from typing import Any

from media_probe import probe_path

DURATION_EPS = 1e-3


def make_media_qc(artifact_store: str | Path):
    """Bind the verifier to the artifact store and return the handler."""

    def media_qc(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
        from intent_runtime import ContractError

        store = Path(artifact_store)
        if not store.exists():
            raise ContractError("artifact store missing: media_qc cannot verify without evidence")
        parent = None
        for art in parents.values():
            if art.blob_relpath:
                parent = art
                break
        if parent is None:
            raise ContractError("media_qc requires a parent artifact carrying a stored blob")
        blob_path = store / parent.blob_relpath
        if not blob_path.exists():
            raise ContractError(f"stored blob missing: {parent.blob_relpath}")
        data = blob_path.read_bytes()
        digest = sha256(data).hexdigest()
        if digest != parent.content_hash:
            raise ContractError(
                "blob integrity failure: stored bytes do not match artifact content_hash "
                "(tamper or truncation)"
            )

        report = probe_path(blob_path)
        report["sha256"] = digest
        issues: list[str] = []
        if report.get("zero_bytes"):
            issues.append("blob is empty")
        if not report.get("known_signature"):
            issues.append(f"unknown file signature: {report.get('media_type')}")
        if report.get("media_type") == "video/mp4" and report.get("has_moov_atom") is False and report.get("probe_source") == "ffprobe":
            issues.append("mp4 lacks moov atom (no playable track)")

        claimed_size = parent.content.get("size_bytes") if isinstance(parent.content, dict) else None
        if claimed_size is not None and int(claimed_size) != report["size_bytes"]:
            issues.append(f"claimed size {claimed_size} != probed {report['size_bytes']}")
        claimed_type = parent.content.get("media_type") if isinstance(parent.content, dict) else None
        if claimed_type and claimed_type != report.get("media_type"):
            issues.append(f"claimed media_type {claimed_type} != probed {report.get('media_type')}")
        required_type = inputs.get("required_media_type")
        if required_type and str(required_type) != report.get("media_type"):
            issues.append(f"required_media_type {required_type} != probed {report.get('media_type')}")

        claimed_duration = parent.content.get("duration_s") if isinstance(parent.content, dict) else None
        duration_probed = report.get("duration_s") is not None
        if duration_probed and claimed_duration is not None:
            try:
                cd = float(claimed_duration)
            except (TypeError, ValueError):
                cd = None
            pd = float(report["duration_s"])
            if cd is not None and not math.isfinite(cd):
                issues.append("claimed duration is not finite")
            elif cd is not None and abs(cd - pd) > DURATION_EPS:
                issues.append(f"claimed duration {cd} != probed {pd}")

        if issues:
            raise ContractError("media QC failed: " + "; ".join(issues))

        content = {
            "kind": "media_qc_report",
            "passed": True,
            "media_type": report.get("media_type"),
            "known_signature": bool(report.get("known_signature")),
            "size_bytes": report.get("size_bytes"),
            "sha256": digest,
            "duration_s": report.get("duration_s"),
            "duration_probed": duration_probed,
            "probe_source": report.get("probe_source"),
            "verified_claim": {
                "size_bytes": claimed_size,
                "duration_s": claimed_duration,
                "media_type": claimed_type,
            },
            "issues": [],
            "verified_parent_blob": parent.blob_relpath,
        }
        return content

    return media_qc


__all__ = ["make_media_qc", "DURATION_EPS"]
