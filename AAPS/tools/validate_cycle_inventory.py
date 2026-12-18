"""Validate the provenance-labelled AAPS cycle contract inventory."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ALLOWED_STATUS = {"UNKNOWN", "ACCEPTED", "ACCEPTED / LOCKED", "REGISTERED (reported)", "PROPOSED NEXT"}
ALLOWED_EVIDENCE = {"CHAT-RECOVERED", "RECONSTRUCTED", "HISTORICAL", "PROPOSED"}
ALLOWED_MATURITY = {"NOT_RECOVERED", "PARTIAL", "RECOVERED"}
class InventoryError(ValueError):
    pass

def validate_inventory(data):
    errors = []
    if not isinstance(data, dict):
        return ["root must be an object"]
    if data.get("schema_version") != "0.1.0":
        errors.append("schema_version must be 0.1.0")
    if data.get("kind") != "provenance_labelled_cycle_contract_inventory":
        errors.append("unexpected kind")
    if data.get("canonical") is not False:
        errors.append("canonical must remain false")
    if data.get("status") != "PARTIAL":
        errors.append("status must remain PARTIAL")
    cycles = data.get("cycles")
    if not isinstance(cycles, list) or not cycles:
        return errors + ["cycles must be a non-empty array"]
    ids = set()
    for i, cycle in enumerate(cycles):
        p = f"cycles[{i}]"
        if not isinstance(cycle, dict):
            errors.append(f"{p} must be an object")
            continue
        for field in ("id", "name", "status", "status_evidence", "contract_maturity", "specification", "dossier"):
            if not isinstance(cycle.get(field), str) or not cycle[field].strip():
                errors.append(f"{p}.{field} must be a non-empty string")
        cid = cycle.get("id")
        if isinstance(cid, str):
            if cid in ids: errors.append(f"duplicate cycle id: {cid}")
            ids.add(cid)
        if cycle.get("status") not in ALLOWED_STATUS:
            errors.append(f"{p}.status is not allowed")
        if cycle.get("status_evidence") not in ALLOWED_EVIDENCE:
            errors.append(f"{p}.status_evidence is not allowed")
        if cycle.get("contract_maturity") not in ALLOWED_MATURITY:
            errors.append(f"{p}.contract_maturity is not allowed")
        if cycle.get("status_evidence") == "PROPOSED" and cycle.get("status") != "PROPOSED NEXT":
            errors.append(f"{p}: proposal cannot claim acceptance/registration")
        if cycle.get("status") in {"ACCEPTED", "ACCEPTED / LOCKED"} and cycle.get("status_evidence") != "CHAT-RECOVERED":
            errors.append(f"{p}: accepted status requires CHAT-RECOVERED evidence")
        if cycle.get("status") == "REGISTERED (reported)" and cycle.get("status_evidence") != "CHAT-RECOVERED":
            errors.append(f"{p}: reported registration must retain chat provenance")
        if cycle.get("specification") != "UNKNOWN" and cycle.get("contract_maturity") != "RECOVERED":
            errors.append(f"{p}: specification locator requires RECOVERED maturity")
    # Dossier locators must resolve inside this checkout; a valid-looking JSON
    # record must not point at a missing or path-traversing evidence file.
    repo_root = Path(__file__).resolve().parents[2]
    for i, cycle in enumerate(cycles):
        if not isinstance(cycle, dict):
            continue
        dossier = cycle.get("dossier")
        if isinstance(dossier, str) and dossier.strip():
            candidate = (repo_root / dossier).resolve()
            try:
                candidate.relative_to(repo_root)
            except ValueError:
                errors.append(f"cycles[{i}].dossier escapes repository root")
            else:
                if not candidate.is_file():
                    errors.append(f"cycles[{i}].dossier does not exist: {dossier}")

    edges = data.get("dependency_edges")
    if not isinstance(edges, list):
        return errors + ["dependency_edges must be an array"]
    seen = set()
    for i, edge in enumerate(edges):
        p = f"dependency_edges[{i}]"
        if not isinstance(edge, dict):
            errors.append(f"{p} must be an object")
            continue
        src, dst = edge.get("from"), edge.get("to")
        if src not in ids: errors.append(f"{p}.from references unknown cycle: {src}")
        if dst not in ids: errors.append(f"{p}.to references unknown cycle: {dst}")
        key = (src, dst)
        if key in seen: errors.append(f"duplicate dependency edge: {src}->{dst}")
        seen.add(key)
        if edge.get("executable") is not False:
            errors.append(f"{p}: reconstructed edge must remain non-executable")
        if edge.get("contract") != "UNKNOWN":
            errors.append(f"{p}: edge contract must remain UNKNOWN")
        if edge.get("evidence_class") != "RECONSTRUCTED":
            errors.append(f"{p}: edge evidence must remain RECONSTRUCTED")
    # Reconstructed edges are not executable, but a cycle in the claimed
    # dependency contour is still a data-quality defect worth surfacing.
    adjacency = {node: [] for node in ids}
    for edge in edges:
        if isinstance(edge, dict) and edge.get("from") in ids and edge.get("to") in ids:
            adjacency[edge["from"]].append(edge["to"])
    visiting, visited = set(), set()
    def visit(node):
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for child in adjacency[node]:
            if visit(child):
                return True
        visiting.remove(node)
        visited.add(node)
        return False
    if any(visit(node) for node in adjacency if node not in visited):
        errors.append("dependency_edges contain a directed cycle")
    return errors

def main():
    path = Path(__file__).resolve().parents[1] / "registry" / "cycle_contract_inventory.v0.1.0.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 2
    errors = validate_inventory(data)
    if errors:
        for error in errors: print(f"FAIL: {error}", file=sys.stderr)
        print(f"INVALID: {len(errors)} issue(s)"); return 1
    print(f"VALID: {len(data['cycles'])} cycles, {len(data['dependency_edges'])} non-executable reconstructed edges; canonical=false; status=PARTIAL")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
