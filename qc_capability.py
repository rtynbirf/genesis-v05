"""QC evaluation capability — measurable checks against parent artifacts."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import json


def _default_qc_path() -> Path:
    return Path(__file__).resolve().parent / "genesis" / "production" / "qc_registry_core.json"


def load_qc_registry(path: str | Path | None = None) -> dict[str, Any]:
    p = Path(path) if path else _default_qc_path()
    data = json.loads(p.read_text(encoding="utf-8"))
    if data.get("schema") != "genesis.qc_registry.v1":
        raise ValueError(f"unsupported qc schema: {data.get('schema')}")
    return data


def _metric_value(content: dict[str, Any], metric: str) -> Any:
    if metric == "beat_count":
        return len(content.get("beats") or [])
    if metric == "panel_count":
        return int(content.get("panel_count") or len(content.get("panels") or []))
    if metric == "duration_s":
        return float(content.get("duration_s") or 0)
    if metric == "media_is_null":
        return content.get("media") is None
    if metric == "upstream_count":
        return len(content.get("upstream") or {})
    if metric == "frame_count":
        return int(content.get("frame_count") or len(content.get("frames") or []))
    if metric == "size_bytes":
        value = content.get("size_bytes")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"size_bytes is not a number: {value!r}")
        return int(value)
    if metric == "known_signature":
        return bool(content.get("known_signature"))
    if metric == "passed":
        return bool(content.get("passed"))
    raise ValueError(f"unknown metric: {metric}")


def _compare(value: Any, op: str, threshold: Any) -> bool:
    if op == "gte":
        return value >= threshold
    if op == "gt":
        return value > threshold
    if op == "lte":
        return value <= threshold
    if op == "lt":
        return value < threshold
    if op == "eq":
        return value == threshold
    if op == "neq":
        return value != threshold
    raise ValueError(f"unknown op: {op}")


def evaluate_artifact(content: dict[str, Any], checks: dict[str, Any]) -> list[dict[str, Any]]:
    kind = content.get("kind")
    results = []
    for cid, check in sorted(checks.items()):
        if check.get("applies_to") != kind:
            continue
        metric = check["metric"]
        when = check.get("when")
        if when and not content.get(when):
            results.append(
                {
                    "check_id": cid,
                    "name": check.get("name", cid),
                    "metric": metric,
                    "verdict": "SKIP",
                    "reason": f"condition '{when}' not satisfied on artifact",
                }
            )
            continue
        try:
            value = _metric_value(content, metric)
            ok = _compare(value, check["op"], check["threshold"])
            results.append(
                {
                    "check_id": cid,
                    "name": check.get("name", cid),
                    "metric": metric,
                    "value": value,
                    "op": check["op"],
                    "threshold": check["threshold"],
                    "verdict": "PASS" if ok else "FAIL",
                }
            )
        except Exception as exc:
            results.append(
                {
                    "check_id": cid,
                    "name": check.get("name", cid),
                    "metric": metric,
                    "verdict": "FAIL",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
    return results


def master_package(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    """Assemble structural master from upstream packages (no binary media)."""
    from intent_runtime import ContractError

    upstream = {}
    for tid, art in sorted(parents.items()):
        if isinstance(art.content, dict) and art.content.get("kind"):
            upstream[tid] = {
                "kind": art.content["kind"],
                "content_hash": art.content_hash,
            }
    if not upstream and not inputs.get("allow_empty"):
        raise ContractError("master requires at least one parent package")
    return {
        "kind": "master_package",
        "title": str(inputs.get("title", "CORE master")),
        "upstream": upstream,
        "upstream_count": len(upstream),
        "media": None,
    }


def qc_report(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    """Run QC registry checks on all parent artifacts; fail-closed overall."""
    from intent_runtime import ContractError

    registry = load_qc_registry(inputs.get("registry_path"))
    checks = registry.get("checks") or {}
    all_results: list[dict[str, Any]] = []
    for tid, art in sorted(parents.items()):
        if not isinstance(art.content, dict):
            continue
        for row in evaluate_artifact(art.content, checks):
            row["task_id"] = tid
            all_results.append(row)
    if not all_results and inputs.get("require_checks", True):
        raise ContractError("qc_report found no applicable checks on parents")
    failed = [r for r in all_results if r.get("verdict") == "FAIL"]
    skipped = [r for r in all_results if r.get("verdict") == "SKIP"]
    overall = "PASS" if not failed else "FAIL"
    return {
        "kind": "qc_report",
        "overall": overall,
        "check_count": len(all_results),
        "fail_count": len(failed),
        "skip_count": len(skipped),
        "skipped_check_ids": [r["check_id"] for r in skipped],
        "results": all_results,
        "profile": registry.get("profile", "CORE"),
    }
