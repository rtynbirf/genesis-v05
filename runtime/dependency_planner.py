"""Deterministic dependency planner for goal-directed GENESIS production graphs.

Planning is pure: it never starts workers or claims that an operation executed.
"""
from collections import defaultdict
import hashlib
import json


class PlanningError(ValueError):
    pass


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class DependencyPlanner:
    def __init__(self, operations):
        self.operations = {}
        for raw in operations:
            op = dict(raw)
            operation_id = op.get("id")
            if not isinstance(operation_id, str) or not operation_id:
                raise PlanningError("every operation requires a non-empty id")
            if operation_id in self.operations:
                raise PlanningError(f"duplicate operation id: {operation_id}")
            dependencies = op.get("depends_on", [])
            if not isinstance(dependencies, list) or len(dependencies) != len(set(dependencies)):
                raise PlanningError(f"depends_on must be a unique list: {operation_id}")
            if operation_id in dependencies:
                raise PlanningError(f"operation cannot depend on itself: {operation_id}")
            op["depends_on"] = sorted(dependencies)
            op["capabilities"] = sorted(set(op.get("capabilities", [])))
            op["resources"] = sorted(set(op.get("resources", [])))
            self.operations[operation_id] = op
        for operation_id, op in self.operations.items():
            missing = sorted(set(op["depends_on"]) - self.operations.keys())
            if missing:
                raise PlanningError(f"{operation_id} has unknown dependencies: {missing}")

    def plan(self, targets, available_capabilities=(), available_resources=()):
        targets = sorted(set(targets))
        if not targets:
            raise PlanningError("at least one target is required")
        unknown = sorted(set(targets) - self.operations.keys())
        if unknown:
            raise PlanningError(f"unknown targets: {unknown}")

        required = set()
        def include(operation_id):
            if operation_id in required:
                return
            required.add(operation_id)
            for parent in self.operations[operation_id]["depends_on"]:
                include(parent)
        for target in targets:
            include(target)

        capabilities = set(available_capabilities)
        resources = set(available_resources)
        blocked = []
        for operation_id in sorted(required):
            op = self.operations[operation_id]
            missing_caps = sorted(set(op["capabilities"]) - capabilities)
            missing_resources = sorted(set(op["resources"]) - resources)
            if missing_caps or missing_resources:
                blocked.append({
                    "operation_id": operation_id,
                    "missing_capabilities": missing_caps,
                    "missing_resources": missing_resources,
                })

        indegree = {key: 0 for key in required}
        children = defaultdict(list)
        for operation_id in required:
            for dependency in self.operations[operation_id]["depends_on"]:
                if dependency in required:
                    indegree[operation_id] += 1
                    children[dependency].append(operation_id)

        ready = sorted(key for key, degree in indegree.items() if degree == 0)
        waves = []
        processed = 0
        while ready:
            wave = ready
            waves.append(wave)
            processed += len(wave)
            next_ready = []
            for operation_id in wave:
                for child in sorted(children[operation_id]):
                    indegree[child] -= 1
                    if indegree[child] == 0:
                        next_ready.append(child)
            ready = sorted(next_ready)
        if processed != len(required):
            cyclic = sorted(key for key, degree in indegree.items() if degree > 0)
            raise PlanningError(f"dependency cycle detected among: {cyclic}")

        operation_rows = []
        for operation_id in sorted(required):
            op = self.operations[operation_id]
            operation_rows.append({
                "id": operation_id,
                "depends_on": op["depends_on"],
                "capabilities": op["capabilities"],
                "resources": op["resources"],
                "action": op.get("action"),
                "parameters": op.get("parameters", {}),
                "execution_state": "PLANNED_NOT_EXECUTED",
            })
        body = {
            "schema": "genesis.executable-plan.v1",
            "targets": targets,
            "operations": operation_rows,
            "parallel_waves": waves,
            "blocked": blocked,
            "plan_state": "BLOCKED" if blocked else "READY_FOR_ORCHESTRATION",
            "execution_claim": "NONE",
        }
        body["plan_sha256"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
        return body
