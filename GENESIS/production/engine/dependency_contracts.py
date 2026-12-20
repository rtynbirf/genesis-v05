"""Evidence-backed dependency contracts for the GENESIS production DAG.

The 1,585-item source catalog does not itself define a complete execution DAG.
This module accepts only explicit contracts with a rationale and traceable
source references; it never infers dependencies from item order or titles.
"""
from __future__ import annotations

import json
from typing import Any

from GENESIS.production.engine.production_queue import ProductionQueue


def load_dependency_contracts(text: str) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"dependency contract JSON is invalid: {exc}") from exc
    if not isinstance(data, dict) or data.get("schema_version") != "1.0":
        raise ValueError("dependency contracts require schema_version 1.0")
    contracts = data.get("contracts")
    if not isinstance(contracts, list):
        raise ValueError("dependency contracts must be a list")
    seen: set[str] = set()
    normalized = []
    for row in contracts:
        if not isinstance(row, dict):
            raise ValueError("each dependency contract must be an object")
        item_id = str(row.get("item_id", "")).strip()
        if not item_id or item_id in seen:
            raise ValueError(f"missing or duplicate dependency contract item_id: {item_id!r}")
        seen.add(item_id)
        dependencies = row.get("depends_on")
        if not isinstance(dependencies, list) or any(not isinstance(x, str) or not x.strip() for x in dependencies):
            raise ValueError(f"{item_id}: depends_on must be a list of item IDs")
        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"{item_id}: duplicate dependency IDs")
        rationale = str(row.get("rationale", "")).strip()
        if not rationale:
            raise ValueError(f"{item_id}: dependency rationale is required")
        references = row.get("evidence_refs")
        if not isinstance(references, list) or not references:
            raise ValueError(f"{item_id}: at least one evidence_ref is required")
        for ref in references:
            if not isinstance(ref, dict) or not str(ref.get("source", "")).strip() or not str(ref.get("locator", "")).strip():
                raise ValueError(f"{item_id}: each evidence_ref requires source and locator")
        normalized.append({
            "item_id": item_id,
            "depends_on": list(dependencies),
            "rationale": rationale,
            "evidence_refs": references,
        })
    return {"schema_version": "1.0", "contracts": normalized}


def apply_dependency_contracts(queue: ProductionQueue, contract_text: str) -> list[str]:
    """Validate all contracts first, then apply them in one deterministic pass.

    A cycle or unknown item aborts before any queue mutation.
    """
    data = load_dependency_contracts(contract_text)
    contracts = data["contracts"]
    known = set(queue.items)
    for row in contracts:
        if row["item_id"] not in known:
            raise ValueError(f"unknown contract item: {row['item_id']}")
        missing = set(row["depends_on"]) - known
        if missing:
            raise ValueError(f"{row['item_id']}: unknown dependencies: {sorted(missing)}")

    proposed = {item_id: tuple(item.dependencies) for item_id, item in queue.items.items()}
    for row in contracts:
        proposed[row["item_id"]] = tuple(row["depends_on"])
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(item_id: str) -> None:
        if item_id in visiting:
            raise ValueError(f"dependency cycle at {item_id}")
        if item_id in visited:
            return
        visiting.add(item_id)
        for dependency in proposed[item_id]:
            visit(dependency)
        visiting.remove(item_id)
        visited.add(item_id)

    for item_id in proposed:
        visit(item_id)

    # All validation has passed. Preserve rationale and source provenance in the
    # append-only queue journal before enabling the corresponding item.
    for row in contracts:
        queue.events.append("DEPENDENCY_CONTRACT_ACCEPTED", row["item_id"], {
            "depends_on": row["depends_on"],
            "rationale": row["rationale"],
            "evidence_refs": row["evidence_refs"],
        })
        queue.configure_dependencies(row["item_id"], row["depends_on"])
    return [row["item_id"] for row in contracts]
