#!/usr/bin/env python3
"""Read-only, evidence-bound GENESIS capability completion and work-package planner.

A capability is complete only when all six dimensions pass, supporting tests and
an exact-baseline CI run are present, an independent acceptance record is bound
to an artifact, and all declared dependencies are complete. This tool never
executes work, changes production gates or authorizes release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

REGISTRY_DEFAULT = "CAPABILITY_REGISTRY_v01.json"
CANONICAL_REPOSITORY = "rtynbirf/genesis-v05"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
CAPABILITY_ID = re.compile(r"^[a-z][a-z0-9_]*$")
WORK_PACKAGE_ID = re.compile(r"^WP-[0-9]{3}$")
ROLE_IDS = {
    "ARCHITECT", "ENGINEER", "INTEGRATOR", "TESTER", "RESEARCHER",
    "EVOLUTION", "INDEPENDENT_WITNESS", "AAPS_ORCHESTRATOR",
}
DIMENSIONS = ("implementation", "integration", "reliability", "security", "observability", "acceptance")
STATE_SETS = {
    "implementation": {"PRESENT", "PARTIAL", "ABSENT", "UNKNOWN"},
    "tests": {"PRESENT", "PARTIAL", "ABSENT", "UNKNOWN"},
    "integration": {"INTEGRATED", "PARTIAL", "NOT_INTEGRATED", "UNKNOWN"},
    "reliability": {"PASS", "PARTIAL", "FAIL", "NOT_RUN", "UNKNOWN", "BLOCKED"},
    "security": {"PASS", "PARTIAL", "FAIL", "NOT_RUN", "UNKNOWN", "BLOCKED"},
    "observability": {"PASS", "PARTIAL", "FAIL", "NOT_RUN", "UNKNOWN", "BLOCKED"},
    "acceptance": {"PASS", "PARTIAL", "FAIL", "NOT_RUN", "UNKNOWN", "BLOCKED"},
    "verification": {"PASS", "FAIL", "NOT_RUN", "UNKNOWN"},
}
PACKAGE_STATES = {"READY", "IN_PROGRESS", "BLOCKED", "NOT_STARTED", "PAUSED", "ACCEPTED"}


def git_blob_sha(data: bytes) -> str:
    """Return Git's SHA-1 blob object id for exact byte content."""
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()


def valid_relpath(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value or value.startswith("/"):
        return False
    if re.match(r"^[A-Za-z]:", value):
        return False
    return all(part not in ("", ".", "..") for part in value.split("/"))


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _positive_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def valid_scope_pattern(value: Any) -> bool:
    if not _nonempty(value) or "\\" in value or value.startswith("/") or re.match(r"^[A-Za-z]:", value):
        return False
    return all(part not in ("", ".", "..") for part in value.split("/"))


def verify_refs(value: Any, label: str, root: Path, errors: list[str]) -> list[dict]:
    if not isinstance(value, list):
        errors.append(f"{label}: expected an array")
        return []
    verified, seen = [], set()
    for index, ref in enumerate(value):
        prefix = f"{label}[{index}]"
        if not isinstance(ref, dict):
            errors.append(f"{prefix}: expected an object")
            continue
        path, expected = ref.get("path"), ref.get("git_blob_sha")
        if not valid_relpath(path):
            errors.append(f"{prefix}: unsafe or invalid repository path")
            continue
        if path in seen:
            errors.append(f"{prefix}: duplicate evidence path {path}")
            continue
        seen.add(path)
        if not isinstance(expected, str) or not HEX40.fullmatch(expected):
            errors.append(f"{prefix}: git_blob_sha must be 40 lowercase hex characters")
            continue
        target = (root / path).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{prefix}: path escapes repository root")
            continue
        if not target.is_file():
            errors.append(f"{prefix}: evidence file does not exist: {path}")
            continue
        actual = git_blob_sha(target.read_bytes())
        if actual != expected:
            errors.append(f"{prefix}: stale evidence for {path}: expected {expected}, observed {actual}")
            continue
        verified.append(ref)
    return verified


def fetch_workflow_run(repository: str, run_id: int, token: str) -> dict:
    if repository != CANONICAL_REPOSITORY:
        raise ValueError(f"live workflow lookup is restricted to {CANONICAL_REPOSITORY}")
    url = f"https://api.github.com/repos/{repository}/actions/runs/{run_id}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "GENESIS-Capability-Completion-Audit",
    })
    try:
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot verify GitHub workflow run {run_id}: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"GitHub workflow run {run_id} response is not an object")
    return payload


def verify_live_run(repository, workflow, run_id, commit, ref, lookup, errors, label) -> bool:
    try:
        run = lookup(repository, run_id)
    except Exception as exc:
        errors.append(f"{label}: live workflow lookup failed: {exc}")
        return False
    run_repository = (run.get("repository") or {}).get("full_name") if isinstance(run.get("repository"), dict) else None
    expected_path = f".github/workflows/{workflow}.yml"
    checks = {
        "id": run.get("id") == run_id,
        "repository": run_repository == repository,
        "workflow": run.get("path") == expected_path,
        "head_sha": run.get("head_sha") == commit,
        "head_branch": run.get("head_branch") == ref,
        "status": run.get("status") == "completed",
        "conclusion": run.get("conclusion") == "success",
        "event": run.get("event") in {"push", "workflow_dispatch", "workflow_run"},
    }
    failed = [key for key, ok in checks.items() if not ok]
    if failed:
        errors.append(f"{label}: live workflow run does not match pinned evidence ({', '.join(failed)})")
        return False
    return True


def check_dependency_graph(by_id: dict[str, dict], errors: list[str], label: str) -> None:
    visiting, visited = set(), set()

    def visit(item_id: str) -> None:
        if item_id in visiting:
            errors.append(f"{label}: dependency cycle detected at {item_id}")
            return
        if item_id in visited:
            return
        visiting.add(item_id)
        dependencies = by_id[item_id].get("depends_on", [])
        if not isinstance(dependencies, list):
            errors.append(f"{label} {item_id}: depends_on must be an array")
            dependencies = []
        string_dependencies = [x for x in dependencies if isinstance(x, str)]
        if len(dependencies) != len(string_dependencies) or len(string_dependencies) != len(set(string_dependencies)):
            errors.append(f"{label} {item_id}: dependencies must be unique strings")
        for dependency in dependencies:
            if not isinstance(dependency, str) or dependency not in by_id:
                errors.append(f"{label} {item_id}: unknown dependency {dependency}")
                continue
            visit(dependency)
        visiting.remove(item_id)
        visited.add(item_id)

    for item_id in by_id:
        visit(item_id)


def validate_registry(
    document: Any,
    root: Path,
    *,
    workflow_run_lookup: Callable[[str, int], dict] | None = None,
    require_live_run: bool = False,
) -> tuple[list[str], dict]:
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["registry root must be an object"], {}
    if document.get("schema") != "genesis.capability-registry":
        errors.append("schema must be genesis.capability-registry")
    if document.get("version") != "0.2.0":
        errors.append("version must be 0.2.0")
    semantics = document.get("semantics")
    if not isinstance(semantics, dict) or semantics.get("dimensions") != list(DIMENSIONS):
        errors.append("semantics.dimensions must exactly match the six completion dimensions")
    inventory_scope = document.get("inventory_scope")
    if not isinstance(inventory_scope, dict) or inventory_scope.get("not_exhaustive") is not True:
        errors.append("inventory_scope must explicitly preserve UNKNOWN for uninventoried capabilities")

    program = document.get("program")
    if not isinstance(program, dict):
        errors.append("program must be an object")
        program = {}
    for field in ("id", "name", "status", "unit", "objective", "next_step", "authority"):
        if not _nonempty(program.get(field)):
            errors.append(f"program.{field} must be non-empty")
    if program.get("status") != "ACTIVE" or program.get("unit") != "capability":
        errors.append("program must be ACTIVE and use capability as its unit")
    if program.get("authority") != "read_only_inventory_and_work_package_selection":
        errors.append("program authority must remain read-only inventory and work-package selection")
    for field in ("execution_authorized", "production_mutation_authorized", "human_signoff_inferred"):
        if program.get(field) is not False:
            errors.append(f"program.{field} must remain false")
    pause = program.get("production_pause")
    if not isinstance(pause, dict) or pause.get("status") != "ACTIVE":
        errors.append("production_pause must remain ACTIVE in this read-only program")

    baseline = document.get("baseline")
    if not isinstance(baseline, dict):
        errors.append("baseline must be an object")
        baseline = {}
    repository, ref, commit = baseline.get("repository"), baseline.get("ref"), baseline.get("commit")
    workflow, run_id = baseline.get("workflow"), baseline.get("workflow_run_id")
    if repository != CANONICAL_REPOSITORY:
        errors.append(f"baseline.repository must be {CANONICAL_REPOSITORY}")
    if not _nonempty(ref):
        errors.append("baseline.ref must be non-empty")
    if not isinstance(commit, str) or not HEX40.fullmatch(commit):
        errors.append("baseline.commit must be a 40-character lowercase commit SHA")
    if not isinstance(baseline.get("tree_sha"), str) or not HEX40.fullmatch(baseline["tree_sha"]):
        errors.append("baseline.tree_sha must be a 40-character lowercase tree SHA")
    if not _nonempty(workflow):
        errors.append("baseline.workflow must be non-empty")
    if not _positive_int(run_id):
        errors.append("baseline.workflow_run_id must be a positive integer")
    if baseline.get("workflow_conclusion") != "success":
        errors.append("baseline.workflow_conclusion must be success")

    roles = document.get("roles")
    if not isinstance(roles, list):
        errors.append("roles must be an array")
        roles = []
    role_ids = set()
    for index, role in enumerate(roles):
        if not isinstance(role, dict) or not _nonempty(role.get("id")) or not _nonempty(role.get("responsibility")):
            errors.append(f"roles[{index}] requires id and responsibility")
            continue
        if role["id"] in role_ids:
            errors.append(f"duplicate role id: {role['id']}")
        role_ids.add(role["id"])
    missing_roles = ROLE_IDS - role_ids
    if missing_roles:
        errors.append(f"missing required roles: {sorted(missing_roles)}")

    capabilities = document.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities:
        errors.append("capabilities must be a non-empty array")
        capabilities = []
    by_id = {}
    for index, cap in enumerate(capabilities):
        if not isinstance(cap, dict):
            errors.append(f"capabilities[{index}] must be an object")
            continue
        cap_id = cap.get("id")
        if not isinstance(cap_id, str) or not CAPABILITY_ID.fullmatch(cap_id):
            errors.append(f"capabilities[{index}].id is invalid")
            continue
        if cap_id in by_id:
            errors.append(f"duplicate capability id: {cap_id}")
            continue
        by_id[cap_id] = cap
    check_dependency_graph(by_id, errors, "capability")

    run_cache: dict[int, bool] = {}
    items = {}
    for cap_id, cap in by_id.items():
        owner, verifier_role = cap.get("owner"), cap.get("independent_verifier")
        if owner not in role_ids:
            errors.append(f"{cap_id}: owner must name a declared role")
        if verifier_role not in role_ids:
            errors.append(f"{cap_id}: independent_verifier must name a declared role")
        if owner == verifier_role:
            errors.append(f"{cap_id}: owner and independent_verifier must be different roles")
        if not _nonempty(cap.get("blocker")):
            errors.append(f"{cap_id}: blocker must be non-empty")
        if not _nonempty(cap.get("next_step")):
            errors.append(f"{cap_id}: next_step must be non-empty")
        priority = cap.get("priority")
        if not isinstance(priority, int) or isinstance(priority, bool) or priority not in range(1, 6):
            errors.append(f"{cap_id}: priority must be an integer from 1 to 5")

        blocks = {}
        for name, allowed in STATE_SETS.items():
            block = cap.get(name)
            if not isinstance(block, dict):
                errors.append(f"{cap_id}.{name} must be an object")
                block = {}
            status = block.get("status")
            if status not in allowed:
                errors.append(f"{cap_id}.{name}.status is invalid")
            evidence = verify_refs(block.get("evidence", []), f"{cap_id}.{name}.evidence", root, errors)
            if name in {"implementation", "tests"} and status in {"PRESENT", "PARTIAL"} and not evidence:
                errors.append(f"{cap_id}: {status} {name} requires verified evidence")
            if name == "implementation" and status == "ABSENT" and evidence:
                errors.append(f"{cap_id}: ABSENT implementation cannot carry evidence")
            if name == "tests" and status == "ABSENT" and evidence:
                errors.append(f"{cap_id}: ABSENT tests cannot carry evidence")
            if name == "integration" and status in {"INTEGRATED", "PARTIAL"} and not evidence:
                errors.append(f"{cap_id}: {status} integration requires verified evidence")
            if name == "integration" and status == "NOT_INTEGRATED" and evidence:
                errors.append(f"{cap_id}: NOT_INTEGRATED cannot carry integration evidence")
            if name in {"reliability", "security", "observability", "acceptance"} and status in {"PASS", "PARTIAL"} and not evidence:
                errors.append(f"{cap_id}: {status} {name} requires verified evidence")
            if status == "NOT_RUN" and evidence:
                errors.append(f"{cap_id}: NOT_RUN {name} cannot carry evidence")
            blocks[name] = {"status": status or "UNKNOWN", "evidence": evidence}

        verification_raw = cap.get("verification", {})
        verification_observed = False
        if blocks["verification"]["status"] == "PASS":
            if verification_raw.get("workflow") != workflow:
                errors.append(f"{cap_id}: PASS verification workflow must match baseline.workflow")
            if verification_raw.get("run_id") != run_id:
                errors.append(f"{cap_id}: PASS verification run_id must match baseline.workflow_run_id")
            if verification_raw.get("run_head_sha") != commit:
                errors.append(f"{cap_id}: PASS verification must be bound to baseline.commit")
            if verification_raw.get("conclusion") != "success":
                errors.append(f"{cap_id}: PASS verification requires success conclusion")
            if workflow_run_lookup is not None and _positive_int(run_id):
                if run_id not in run_cache:
                    run_cache[run_id] = verify_live_run(repository, workflow, run_id, commit, ref,
                                                        workflow_run_lookup, errors, f"{cap_id}.verification")
                verification_observed = run_cache[run_id]
            elif require_live_run:
                errors.append(f"{cap_id}: live workflow-run verification is required but unavailable")
        elif any(verification_raw.get(key) is not None for key in ("run_id", "run_head_sha", "conclusion", "workflow")):
            errors.append(f"{cap_id}: non-PASS verification cannot carry success evidence")

        acceptance_witness_observed = False
        if blocks["acceptance"]["status"] == "PASS":
            acceptance = cap.get("acceptance", {})
            witness = acceptance.get("witness") if isinstance(acceptance, dict) else None
            if not isinstance(witness, dict):
                errors.append(f"{cap_id}: PASS acceptance requires an independent witness record")
            else:
                producer, verifier = witness.get("producer_id"), witness.get("verifier_id")
                if not _nonempty(producer) or not _nonempty(verifier) or producer == verifier:
                    errors.append(f"{cap_id}: acceptance witness requires distinct producer_id and verifier_id")
                if witness.get("independent") is not True:
                    errors.append(f"{cap_id}: acceptance witness must explicitly declare independent=true")
                if witness.get("run_head_sha") != commit:
                    errors.append(f"{cap_id}: acceptance witness must be pinned to baseline.commit")
                witness_run = witness.get("run_id")
                if not _positive_int(witness_run) or witness_run == run_id:
                    errors.append(f"{cap_id}: acceptance witness requires a separate positive run_id")
                witness_workflow = witness.get("workflow")
                if not _nonempty(witness_workflow) or not _nonempty(witness.get("run_ref")):
                    errors.append(f"{cap_id}: acceptance witness requires workflow and run_ref")
                artifact_path, artifact_sha = witness.get("artifact_path"), witness.get("artifact_sha256")
                if not valid_relpath(artifact_path) or not isinstance(artifact_sha, str) or not HEX64.fullmatch(artifact_sha):
                    errors.append(f"{cap_id}: acceptance witness requires safe artifact_path and SHA-256")
                else:
                    target = (root / artifact_path).resolve()
                    try:
                        target.relative_to(root.resolve())
                    except ValueError:
                        errors.append(f"{cap_id}: acceptance artifact escapes repository root")
                    else:
                        if not target.is_file():
                            errors.append(f"{cap_id}: acceptance artifact does not exist")
                        elif hashlib.sha256(target.read_bytes()).hexdigest() != artifact_sha:
                            errors.append(f"{cap_id}: acceptance artifact SHA-256 mismatch")
                if workflow_run_lookup is not None and _positive_int(witness_run) and _nonempty(witness_workflow):
                    if witness_run not in run_cache:
                        run_cache[witness_run] = verify_live_run(
                            repository, witness_workflow, witness_run, commit, ref,
                            workflow_run_lookup, errors, f"{cap_id}.acceptance.witness"
                        )
                    acceptance_witness_observed = run_cache[witness_run]
                elif require_live_run:
                    errors.append(f"{cap_id}: live acceptance-witness run verification is required")
        elif isinstance(cap.get("acceptance"), dict) and cap["acceptance"].get("witness") is not None:
            errors.append(f"{cap_id}: non-PASS acceptance cannot carry a success witness")

        deps = cap.get("depends_on", [])
        if not isinstance(deps, list):
            deps = []
        items[cap_id] = {
            "id": cap_id, "name": cap.get("name", cap_id), "owner": owner,
            "independent_verifier": verifier_role, "priority": priority,
            "blocker": cap.get("blocker"), "next_step": cap.get("next_step"),
            "implementation": blocks["implementation"]["status"], "tests": blocks["tests"]["status"],
            "integration": blocks["integration"]["status"], "reliability": blocks["reliability"]["status"],
            "security": blocks["security"]["status"], "observability": blocks["observability"]["status"],
            "acceptance": blocks["acceptance"]["status"], "verification": blocks["verification"]["status"],
            "verification_observed": verification_observed,
            "acceptance_witness_observed": acceptance_witness_observed,
            "dependencies": deps,
            "evidence_counts": {name: len(blocks[name]["evidence"]) for name in STATE_SETS},
            "note": cap.get("note", ""),
        }

    complete_cache: dict[str, bool] = {}
    def is_complete(cap_id: str, active: set[str] | None = None) -> bool:
        if cap_id in complete_cache:
            return complete_cache[cap_id]
        active = set() if active is None else active
        if cap_id in active or cap_id not in items:
            return False
        active.add(cap_id)
        item = items[cap_id]
        own = (
            item["implementation"] == "PRESENT" and item["tests"] == "PRESENT"
            and item["integration"] == "INTEGRATED"
            and all(item[dimension] == "PASS" for dimension in DIMENSIONS[2:])
            and item["verification"] == "PASS" and item["verification_observed"]
            and item["acceptance_witness_observed"]
        )
        result = own and all(is_complete(dep, active.copy()) for dep in item["dependencies"])
        complete_cache[cap_id] = result
        return result

    for item in items.values():
        item["complete"] = is_complete(item["id"])
    for item in items.values():
        blockers = []
        for field, expected in (
            ("implementation","PRESENT"),("tests","PRESENT"),("integration","INTEGRATED"),
            ("reliability","PASS"),("security","PASS"),("observability","PASS"),
            ("acceptance","PASS"),("verification","PASS")
        ):
            if item[field] != expected:
                blockers.append(f"{field}:{item[field]}")
        if item["verification"] == "PASS" and not item["verification_observed"]:
            blockers.append("verification:live_run_not_observed")
        if item["acceptance"] == "PASS" and not item["acceptance_witness_observed"]:
            blockers.append("acceptance:independent_witness_not_observed")
        for dependency in item["dependencies"]:
            if dependency in items and not items[dependency]["complete"]:
                blockers.append(f"dependency:{dependency}")
        item["blockers"] = blockers

    packages = document.get("work_packages")
    if not isinstance(packages, list) or not packages:
        errors.append("work_packages must be a non-empty array")
        packages = []
    package_by_id = {}
    for index, package in enumerate(packages):
        if not isinstance(package, dict):
            errors.append(f"work_packages[{index}] must be an object")
            continue
        package_id = package.get("id")
        if not isinstance(package_id, str) or not WORK_PACKAGE_ID.fullmatch(package_id):
            errors.append(f"work_packages[{index}].id is invalid")
            continue
        if package_id in package_by_id:
            errors.append(f"duplicate work package id: {package_id}")
            continue
        package_by_id[package_id] = package
    check_dependency_graph(package_by_id, errors, "work package")

    package_items = []
    for package_id, package in package_by_id.items():
        owner, verifier = package.get("owner"), package.get("independent_verifier")
        if owner not in role_ids or verifier not in role_ids or owner == verifier:
            errors.append(f"{package_id}: owner and independent_verifier must be distinct declared roles")
        if package.get("status") not in PACKAGE_STATES:
            errors.append(f"{package_id}: invalid work package status")
        priority = package.get("priority")
        if not isinstance(priority, int) or isinstance(priority, bool) or priority not in range(1, 6):
            errors.append(f"{package_id}: priority must be an integer from 1 to 5")
        for field in ("title", "parallel_group", "blocker", "next_step", "rollback"):
            if not _nonempty(package.get(field)):
                errors.append(f"{package_id}: {field} must be non-empty")
        cap_ids = package.get("capability_ids")
        if not isinstance(cap_ids, list) or not cap_ids:
            errors.append(f"{package_id}: capability_ids must be a non-empty array")
            cap_ids = []
        string_cap_ids = [x for x in cap_ids if isinstance(x, str)]
        if len(cap_ids) != len(string_cap_ids) or len(string_cap_ids) != len(set(string_cap_ids)):
            errors.append(f"{package_id}: capability_ids must be unique strings")
        for cap_id in cap_ids:
            if cap_id not in items:
                errors.append(f"{package_id}: unknown capability {cap_id}")
        allowed_paths = package.get("allowed_paths")
        if not isinstance(allowed_paths, list) or not allowed_paths or any(not valid_scope_pattern(x) for x in allowed_paths):
            errors.append(f"{package_id}: allowed_paths must be safe non-empty repository path patterns")
        acceptance = package.get("acceptance")
        if not isinstance(acceptance, dict) or not isinstance(acceptance.get("required_evidence"), list) or not acceptance["required_evidence"] or any(not _nonempty(x) for x in acceptance["required_evidence"]):
            errors.append(f"{package_id}: acceptance.required_evidence must be a non-empty array of strings")
        elif not isinstance(acceptance.get("human_gate"), bool) or not isinstance(acceptance.get("production_side_effects"), bool):
            errors.append(f"{package_id}: acceptance human_gate and production_side_effects must be booleans")
        elif acceptance["production_side_effects"] and (not acceptance["human_gate"] or package.get("status") != "PAUSED"):
            errors.append(f"{package_id}: production side effects require a human gate and PAUSED status")
        candidate = package.get("candidate")
        if candidate is not None:
            if not isinstance(candidate, dict):
                errors.append(f"{package_id}: candidate must be an object or null")
            else:
                if not _positive_int(candidate.get("pull_request")):
                    errors.append(f"{package_id}: candidate.pull_request must be positive")
                if not _nonempty(candidate.get("branch")) or not _nonempty(candidate.get("status")):
                    errors.append(f"{package_id}: candidate.branch and candidate.status must be non-empty")
                if not isinstance(candidate.get("head_sha"), str) or not HEX40.fullmatch(candidate["head_sha"]):
                    errors.append(f"{package_id}: candidate.head_sha must be a full SHA")
                if not isinstance(candidate.get("base_sha"), str) or not HEX40.fullmatch(candidate["base_sha"]):
                    errors.append(f"{package_id}: candidate.base_sha must be a full SHA")
                if not isinstance(candidate.get("ahead_by"), int) or not isinstance(candidate.get("behind_by"), int):
                    errors.append(f"{package_id}: candidate ahead_by/behind_by must be integers")
        package_items.append({
            "id":package_id,"title":package.get("title"),"owner":owner,
            "independent_verifier":verifier,"priority":priority,"status":package.get("status"),
            "parallel_group":package.get("parallel_group"),"capability_ids":cap_ids,
            "depends_on":package.get("depends_on",[]),"blocker":package.get("blocker"),
            "next_step":package.get("next_step"),"allowed_paths":allowed_paths,
            "acceptance":acceptance,"candidate":candidate,
        })

    package_complete = {pid: package.get("status") == "ACCEPTED" for pid, package in package_by_id.items()}
    for package_id, package in package_by_id.items():
        dependencies = package.get("depends_on", [])
        if not isinstance(dependencies, list):
            dependencies = []
        deps_accepted = all(package_complete.get(dep, False) for dep in dependencies)
        if package.get("status") == "READY" and not deps_accepted:
            errors.append(f"{package_id}: READY package has dependencies not ACCEPTED")
        if package.get("status") == "ACCEPTED":
            if not deps_accepted:
                errors.append(f"{package_id}: ACCEPTED package has dependencies not ACCEPTED")
            for cap_id in package.get("capability_ids", []):
                if cap_id in items and not items[cap_id]["complete"]:
                    errors.append(f"{package_id}: ACCEPTED package references incomplete capability {cap_id}")

    package_items.sort(key=lambda x: (x["priority"], x["id"]))
    next_packages = [p for p in package_items if p["status"] == "READY" and all(package_complete.get(dep, False) for dep in p["depends_on"])]
    active_packages = [p for p in package_items if p["status"] == "IN_PROGRESS"]
    blocked_packages = [p for p in package_items if p["status"] in {"BLOCKED", "PAUSED"}]
    not_started_packages = [p for p in package_items if p["status"] == "NOT_STARTED"]

    report = {
        "schema":"genesis.capability-completion-report","version":"0.2.0",
        "baseline_commit":commit,"baseline_ref":ref,
        "baseline_run_observed":bool(run_cache.get(run_id,False)) if _positive_int(run_id) else False,
        "capability_count":len(items),
        "complete_count":sum(1 for item in items.values() if item["complete"]),
        "incomplete_count":sum(1 for item in items.values() if not item["complete"]),
        "capabilities":list(items.values()),"work_package_count":len(package_items),
        "active_work_packages":active_packages,"next_work_packages":next_packages,
        "blocked_work_packages":blocked_packages,"not_started_work_packages":not_started_packages,
        "execution_authorized":False,"production_mutation_authorized":False,"human_signoff_inferred":False,
    }
    return errors, report


def current_head(root: Path) -> str | None:
    try:
        result = subprocess.run(["git","-C",str(root),"rev-parse","HEAD"],capture_output=True,text=True,check=True)
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def fetch_branch_head(repository: str, branch: str, token: str) -> str:
    if repository != CANONICAL_REPOSITORY or branch != "main":
        raise ValueError("baseline branch lookup is restricted to canonical main")
    if not _nonempty(token):
        raise ValueError("GITHUB_TOKEN is required for baseline branch lookup")
    url = f"https://api.github.com/repos/{repository}/git/ref/heads/{branch}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "GENESIS-Capability-Completion-Audit",
    })
    try:
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot resolve canonical main head: {exc.__class__.__name__}") from exc
    sha = (payload.get("object") or {}).get("sha") if isinstance(payload, dict) else None
    if not isinstance(sha, str) or not HEX40.fullmatch(sha):
        raise ValueError("canonical main ref returned an invalid commit SHA")
    return sha


def fetch_compare_status(repository: str, base_commit: str, target_commit: str, token: str) -> str:
    if repository != CANONICAL_REPOSITORY:
        raise ValueError(f"live compare is restricted to {CANONICAL_REPOSITORY}")
    if not isinstance(base_commit, str) or not HEX40.fullmatch(base_commit):
        raise ValueError("baseline commit is not a valid SHA")
    if not isinstance(target_commit, str) or not HEX40.fullmatch(target_commit):
        raise ValueError("baseline target is not a valid SHA")
    if not _nonempty(token):
        raise ValueError("GITHUB_TOKEN is required for live ancestry verification")
    url = f"https://api.github.com/repos/{repository}/compare/{base_commit}...{target_commit}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "GENESIS-Capability-Completion-Audit",
    })
    try:
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot verify baseline ancestry: {exc.__class__.__name__}") from exc
    status = payload.get("status") if isinstance(payload, dict) else None
    if status not in {"ahead", "behind", "identical", "diverged"}:
        raise ValueError("GitHub compare returned an unknown ancestry status")
    return status


def compare_status_is_ancestor(status: str) -> bool:
    """GitHub compare 'ahead' means target descends from baseline."""
    return status in {"ahead", "identical"}


def local_baseline_is_ancestor(root: Path, baseline_commit: str, head_commit: str) -> tuple[bool | None, str | None]:
    """Local-only fallback for full repository clones without GitHub event context."""
    if not isinstance(baseline_commit, str) or not HEX40.fullmatch(baseline_commit):
        return None, "baseline commit is not a valid SHA"
    if not isinstance(head_commit, str) or not HEX40.fullmatch(head_commit):
        return None, "checkout HEAD is not a valid SHA"
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", baseline_commit, head_commit],
            capture_output=True, text=True, check=False,
        )
    except OSError as exc:
        return None, f"local git ancestry check unavailable: {exc.__class__.__name__}"
    if result.returncode == 0:
        return True, None
    if result.returncode == 1:
        return False, None
    return None, f"local git ancestry check failed (exit={result.returncode})"


def baseline_target_from_event(
    event_name: str, event: Any, main_head_lookup: Callable[[], str]
) -> tuple[str | None, str]:
    """Resolve the stable base commit represented by a GitHub event."""
    if not isinstance(event, dict):
        return None, "event payload is not an object"
    if event_name == "pull_request":
        pull_request = event.get("pull_request")
        base = pull_request.get("base") if isinstance(pull_request, dict) else None
        target = base.get("sha") if isinstance(base, dict) else None
        if isinstance(target, str) and HEX40.fullmatch(target):
            return target, "pull_request.base.sha"
        return None, "pull_request event has no valid base SHA"
    if event_name == "push":
        if event.get("ref") == "refs/heads/main":
            target = event.get("before")
            if isinstance(target, str) and HEX40.fullmatch(target):
                return target, "push.before"
            return None, "main push event has no valid before SHA"
        try:
            target = main_head_lookup()
        except Exception as exc:
            return None, f"cannot resolve main baseline: {exc.__class__.__name__}"
        return target, "refs/heads/main"
    if event_name == "workflow_dispatch":
        try:
            target = main_head_lookup()
        except Exception as exc:
            return None, f"cannot resolve main baseline: {exc.__class__.__name__}"
        return target, "refs/heads/main"
    return None, f"unsupported GitHub event for baseline resolution: {event_name or 'UNKNOWN'}"


def event_payload() -> tuple[str, dict]:
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        return event_name, {}
    try:
        payload = json.loads(Path(event_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return event_name, {}
    return event_name, payload if isinstance(payload, dict) else {}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=".",help="repository checkout root")
    parser.add_argument("--registry",default=REGISTRY_DEFAULT,help="registry path relative to root")
    parser.add_argument("--require-live-run-verification",action="store_true")
    args = parser.parse_args(argv)
    root=Path(args.root).resolve()
    registry_path=(root/args.registry).resolve()
    try:
        registry_path.relative_to(root)
    except ValueError:
        print("ERROR: registry path escapes repository root",file=sys.stderr)
        return 2
    try:
        document=json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read capability registry: {exc}",file=sys.stderr)
        return 2
    token=os.environ.get("GITHUB_TOKEN")
    lookup=(lambda repository,run_id:fetch_workflow_run(repository,run_id,token)) if token else None
    errors,report=validate_registry(document,root,workflow_run_lookup=lookup,require_live_run=args.require_live_run_verification)
    head=current_head(root)
    report["current_head"]=head
    event_name, event = event_payload()
    if event_name:
        target, target_source = baseline_target_from_event(
            event_name, event,
            lambda: fetch_branch_head(CANONICAL_REPOSITORY, "main", token or ""),
        )
    else:
        target, target_source = head, "local checkout HEAD"
    report["baseline_target_commit"]=target
    report["baseline_target_source"]=target_source
    baseline_ancestor = None
    if not target:
        errors.append("cannot determine stable baseline target for this checkout")
    elif not event_name and not token:
        baseline_ancestor, ancestry_error = local_baseline_is_ancestor(
            root, report.get("baseline_commit"), target
        )
        if ancestry_error:
            errors.append(ancestry_error)
        elif baseline_ancestor is False:
            errors.append("baseline.commit is not an ancestor of local checkout HEAD")
    else:
        try:
            compare_status = fetch_compare_status(
                CANONICAL_REPOSITORY, report.get("baseline_commit"), target, token or ""
            )
            baseline_ancestor = compare_status_is_ancestor(compare_status)
            if not baseline_ancestor:
                errors.append(f"baseline.commit is not an ancestor of target (compare status={compare_status})")
        except Exception as exc:
            errors.append(f"baseline ancestry verification failed: {exc}")
    report["baseline_is_ancestor_of_target"]=baseline_ancestor
    report["validation"]="FAIL" if errors else "PASS"
    print(json.dumps(report,ensure_ascii=False,indent=2))
    for error in errors:
        print(f"ERROR: {error}",file=sys.stderr)
    return 1 if errors else 0


if __name__=="__main__":
    raise SystemExit(main())
