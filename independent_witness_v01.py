#!/usr/bin/env python3
"""Independent, stdlib-only verifier for GENESIS Operator Genesis run artifacts.

This module deliberately does not import engine_v0_2, meta_operator, witness_v05
or run_operator_genesis. It independently checks the serialized event chain,
operator-version hashes, rule replay, emergent-capability claim and final state.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

VERIFIER_ID = "independent_witness_v01.py"
PRODUCER_ID = "run_operator_genesis.py"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
ALLOWED_OPS = {"set", "append_capability", "derive"}
PROTECTED_KEYS = {"identity", "origin", "history"}


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def replay_rules(rules: list[dict], case: dict) -> dict | None:
    """Independent rule interpreter; never calls producer execution helpers."""
    if not isinstance(rules, list) or not isinstance(case, dict):
        return None
    state = json.loads(canonical(case))
    state.setdefault("data", {})
    state.setdefault("capabilities", [])
    if not isinstance(state["data"], dict) or not isinstance(state["capabilities"], list):
        return None
    for rule in rules:
        if not isinstance(rule, dict):
            return None
        op, key, value = rule.get("op"), rule.get("key"), rule.get("value")
        if not isinstance(key, str) or not key or key in PROTECTED_KEYS:
            return None
        if op == "set":
            state["data"][key] = copy.deepcopy(value)
        elif op == "append_capability":
            if key != "capabilities":
                return None
            if value not in state["capabilities"]:
                state["capabilities"].append(copy.deepcopy(value))
        elif op == "derive":
            source = state["data"].get(str(value))
            if not isinstance(source, list):
                return None
            state["data"][key] = len(source)
        else:
            return None
    return state


def reachable_keys(rules: list[dict], cases: list[dict]) -> list[str]:
    keys: set[str] = set()
    for case in cases:
        state = replay_rules(rules, case)
        if state is not None:
            keys.update(state["data"].keys())
    return sorted(keys)


def verify_operator_versions(versions: Any) -> tuple[list[str], set[str]]:
    errors: list[str] = []
    hashes: set[str] = set()
    if not isinstance(versions, list) or not versions:
        return ["operator_versions must be a non-empty array"], hashes
    previous_hash = None
    previous_depth = -1
    for index, version in enumerate(versions):
        label = f"operator_versions[{index}]"
        if not isinstance(version, dict):
            errors.append(f"{label} must be an object")
            continue
        if version.get("version") != index:
            errors.append(f"{label}: version sequence is not contiguous")
        if not isinstance(version.get("rules"), list):
            errors.append(f"{label}: rules must be an array")
            continue
        if version.get("parent_hash") != previous_hash:
            errors.append(f"{label}: parent_hash does not match previous operator")
        expected_depth = 0 if index == 0 else previous_depth + 1
        depth = version.get("depth")
        if isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
            errors.append(f"{label}: depth must be a non-negative integer")
        elif depth != expected_depth:
            errors.append(f"{label}: lineage depth mismatch")
        body = {
            "version": version.get("version"),
            "rules": version.get("rules"),
            "parent_hash": version.get("parent_hash"),
        }
        observed = digest(body)
        operator_hash = version.get("operator_hash")
        if operator_hash != observed:
            errors.append(f"{label}: operator_hash mismatch")
        if not isinstance(operator_hash, str) or not HEX64.fullmatch(operator_hash):
            errors.append(f"{label}: operator_hash must be 64 lowercase hex characters")
        else:
            hashes.add(operator_hash)
        for rule_index, rule in enumerate(version["rules"]):
            if not isinstance(rule, dict) or rule.get("op") not in ALLOWED_OPS:
                errors.append(f"{label}.rules[{rule_index}]: unsupported rule")
        previous_hash = operator_hash
        # Continue from the expected depth even when an untrusted artifact
        # supplies a malformed depth; verification must report INVALID, not crash.
        previous_depth = expected_depth
    return errors, hashes


def verify_event_chain(events: Any, operator_hashes: set[str]) -> list[str]:
    errors: list[str] = []
    if not isinstance(events, list) or not events:
        return ["events must be a non-empty array"]
    previous = None
    previous_state_hash = None
    required = ("seq", "kind", "before_hash", "after_hash", "operator_hash", "payload", "previous_event_hash")
    for index, event in enumerate(events):
        label = f"events[{index}]"
        if not isinstance(event, dict):
            errors.append(f"{label} must be an object")
            continue
        missing = [field for field in (*required, "event_hash") if field not in event]
        if missing:
            errors.append(f"{label}: missing fields {missing}")
            continue
        if event.get("seq") != index:
            errors.append(f"{label}: sequence number mismatch")
        if event.get("previous_event_hash") != previous:
            errors.append(f"{label}: previous event hash mismatch")
        if index > 0 and event.get("before_hash") != previous_state_hash:
            errors.append(f"{label}: state transition is discontinuous")
        for field in ("before_hash", "after_hash", "operator_hash", "event_hash"):
            value = event.get(field)
            if not isinstance(value, str) or not HEX64.fullmatch(value):
                errors.append(f"{label}: {field} must be 64 lowercase hex characters")
        if event.get("operator_hash") not in operator_hashes:
            errors.append(f"{label}: event references an unknown operator hash")
        body = {field: event.get(field) for field in required}
        if digest(body) != event.get("event_hash"):
            errors.append(f"{label}: event hash mismatch")
        previous = event.get("event_hash")
        previous_state_hash = event.get("after_hash")
    return errors


def verify_emergence(document: dict) -> tuple[list[str], dict]:
    errors: list[str] = []
    cases = document.get("control_cases")
    child = document.get("child_rules")
    parents = document.get("parent_rules")
    versions = document.get("operator_versions")
    if not isinstance(cases, list) or not cases or not isinstance(child, list) or not isinstance(parents, list):
        return ["control_cases, child_rules and parent_rules must be non-empty arrays"], {}
    if (not isinstance(versions, list) or not versions
            or any(not isinstance(version, dict) or not isinstance(version.get("rules"), list)
                   for version in versions)):
        return ["operator_versions must be objects with rules arrays"], {}
    if child != versions[-1].get("rules"):
        errors.append("child_rules do not match the final operator version")
    expected_parents = [version.get("rules") for version in versions[:-1]]
    if parents != expected_parents:
        errors.append("parent_rules do not match preceding operator versions")

    child_keys = reachable_keys(child, cases)
    parent_keys = [reachable_keys(parent, cases) for parent in parents]
    parent_union = set().union(*(set(keys) for keys in parent_keys)) if parent_keys else set()
    emergent = sorted(set(child_keys) - parent_union)
    psi = document.get("psi") if isinstance(document.get("psi"), dict) else {}
    claim = document.get("emergence_claim") if isinstance(document.get("emergence_claim"), dict) else {}
    if psi.get("child_keys") != child_keys:
        errors.append("producer child_keys differ from independent replay")
    if psi.get("parent_keys") != parent_keys:
        errors.append("producer parent_keys differ from independent replay")
    if psi.get("emergent_keys") != emergent or psi.get("emergent") is not bool(emergent):
        errors.append("producer emergent result differs from independent replay")
    if claim.get("emergent_keys") != emergent:
        errors.append("emergence_claim differs from independently observed emergent keys")
    if claim.get("born_from_version") != versions[-1].get("version"):
        errors.append("emergence claim is not pinned to the final operator version")
    return errors, {
        "child_keys": child_keys,
        "parent_keys": parent_keys,
        "emergent_keys": emergent,
        "emergent": bool(emergent),
    }


def verify_final_state(document: dict) -> list[str]:
    errors: list[str] = []
    state = document.get("final_state")
    if not isinstance(state, dict):
        return ["final_state must be an object"]
    for field in ("identity", "origin", "history", "data", "capabilities"):
        if field not in state:
            errors.append(f"final_state missing {field}")
    if digest(state) != document.get("final_state_sha256"):
        errors.append("final_state_sha256 mismatch")
    if state.get("capabilities") != document.get("capabilities"):
        errors.append("capability summary differs from final_state")
    if isinstance(state.get("data"), dict) and len(state["data"]) != document.get("data_keys"):
        errors.append("data_keys differs from final_state")
    versions = document.get("operator_versions", [])
    if versions:
        if not isinstance(versions, list) or not isinstance(versions[-1], dict):
            errors.append("operator_versions final entry must be an object")
        elif document.get("final_operator_hash") != versions[-1].get("operator_hash"):
            errors.append("final_operator_hash differs from final operator version")
    events = document.get("event_ledger", [])
    if events:
        if not isinstance(events, list) or not isinstance(events[-1], dict):
            errors.append("event_ledger final entry must be an object")
        elif events[-1].get("after_hash") != digest(state):
            errors.append("final event after_hash does not bind final_state")
    return errors


def verify_run_document(
    document: Any,
    raw_bytes: bytes,
    expected_commit: str | None = None,
) -> tuple[list[str], dict]:
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["run artifact root must be an object"], {}
    if document.get("schema") != "GENESIS-OPERATOR-GENESIS-0.5":
        errors.append("unexpected producer schema")
    producer = document.get("producer_id")
    if producer != PRODUCER_ID:
        errors.append("producer_id is not the expected GENESIS producer")
    if producer == VERIFIER_ID:
        errors.append("producer and verifier identities must be distinct")
    commit = document.get("commit")
    if not isinstance(commit, str) or not HEX40.fullmatch(commit):
        errors.append("commit must be a full 40-character SHA")
    if expected_commit and commit != expected_commit:
        errors.append("run artifact commit differs from workflow HEAD")

    version_errors, operator_hashes = verify_operator_versions(document.get("operator_versions"))
    errors.extend(version_errors)
    event_errors = verify_event_chain(document.get("event_ledger"), operator_hashes)
    errors.extend(event_errors)
    emergence_errors, replay = verify_emergence(document)
    errors.extend(emergence_errors)
    state_errors = verify_final_state(document)
    errors.extend(state_errors)

    producer_witness = document.get("witness") if isinstance(document.get("witness"), dict) else {}
    novelty = producer_witness.get("novelty") if isinstance(producer_witness.get("novelty"), dict) else {}
    ledger = producer_witness.get("ledger") if isinstance(producer_witness.get("ledger"), dict) else {}
    if document.get("ledger_valid") is not True or ledger.get("verdict") != "CONFIRMED":
        errors.append("producer ledger verdict is not CONFIRMED")
    if novelty.get("verdict") != "CONFIRMED":
        errors.append("producer novelty verdict is not CONFIRMED")

    checks = {
        "event_chain": not event_errors,
        "operator_version_chain": not version_errors,
        "independent_rule_replay": not emergence_errors,
        "final_state_binding": not state_errors,
        "producer_witness_claims": not any("producer" in error for error in errors),
    }
    report = {
        "schema": "GENESIS-INDEPENDENT-WITNESS-0.1",
        "producer_id": producer,
        "verifier_id": VERIFIER_ID,
        "independent": producer != VERIFIER_ID,
        "commit": commit,
        "run_artifact_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "verdict": "CONFIRMED" if not errors else "INVALID",
        "checks": checks,
        "independent_replay": replay,
        "errors": errors,
    }
    return errors, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="operator_genesis_run.json produced by run_operator_genesis.py")
    parser.add_argument("--output", default="independent_witness_report.json")
    parser.add_argument("--expected-commit")
    args = parser.parse_args(argv)
    source = Path(args.input)
    try:
        raw = source.read_bytes()
        document = json.loads(raw.decode("utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read producer artifact: {exc}", file=sys.stderr)
        return 2
    errors, report = verify_run_document(document, raw, args.expected_commit)
    report["artifact_path"] = str(source)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
