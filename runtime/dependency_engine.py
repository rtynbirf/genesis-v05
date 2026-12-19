"""Deterministic DAG planner for executable GENESIS production processes.

A plan is a goal-specific graph, not a fixed pipeline. Independent operations
are grouped into parallel waves; cycles and unresolved dependencies fail closed.
"""
from collections import defaultdict
import json
from pathlib import Path


class PlanError(ValueError):
    pass


class DependencyEngine:
    def __init__(self, plan):
        self.plan = plan
        self.nodes = {}
        self.dependencies = {}
        self._load()

    @classmethod
    def from_json(cls, source):
        if isinstance(source, (str, Path)):
            data = json.loads(Path(source).read_text(encoding="utf-8"))
        else:
            data = source
        return cls(data)

    def _load(self):
        if not isinstance(self.plan, dict) or not isinstance(self.plan.get("processes"), list):
            raise PlanError("plan must contain a processes array")
        for item in self.plan["processes"]:
            if not isinstance(item, dict):
                raise PlanError("each process must be an object")
            process_id = item.get("process_id")
            if not isinstance(process_id, str) or not process_id.strip():
                raise PlanError("each process requires a non-empty process_id")
            if process_id in self.nodes:
                raise PlanError(f"duplicate process_id: {process_id}")
            requires = item.get("requires", [])
            if not isinstance(requires, list) or any(not isinstance(x, str) for x in requires):
                raise PlanError(f"requires must be a string array: {process_id}")
            if len(requires) != len(set(requires)):
                raise PlanError(f"duplicate dependency in process: {process_id}")
            if process_id in requires:
                raise PlanError(f"self dependency: {process_id}")
            self.nodes[process_id] = item
            self.dependencies[process_id] = tuple(requires)
        for process_id, requires in self.dependencies.items():
            missing = sorted(set(requires) - self.nodes.keys())
            if missing:
                raise PlanError(f"unresolved dependencies for {process_id}: {', '.join(missing)}")

    def compile(self):
        remaining = set(self.nodes)
        completed = set()
        waves = []
        while remaining:
            ready = sorted(
                process_id for process_id in remaining
                if set(self.dependencies[process_id]) <= completed
            )
            if not ready:
                cycle = self._find_cycle(remaining)
                raise PlanError("dependency cycle: " + " -> ".join(cycle))
            waves.append(ready)
            completed.update(ready)
            remaining.difference_update(ready)

        ordered = [process_id for wave in waves for process_id in wave]
        return {
            "plan_id": self.plan.get("plan_id", "UNNAMED"),
            "goal": self.plan.get("goal", ""),
            "valid": True,
            "process_count": len(ordered),
            "wave_count": len(waves),
            "parallel_waves": [
                {"wave": index + 1, "processes": wave}
                for index, wave in enumerate(waves)
            ],
            "execution_order": ordered,
            "parallelism_width": max((len(wave) for wave in waves), default=0),
            "processes": {
                process_id: {
                    "requires": list(self.dependencies[process_id]),
                    "capability": self.nodes[process_id].get("capability"),
                    "estimated_duration": self.nodes[process_id].get("estimated_duration"),
                }
                for process_id in ordered
            },
        }

    def _find_cycle(self, remaining):
        visiting, visited, stack = set(), set(), []
        def visit(node):
            visiting.add(node)
            stack.append(node)
            for parent in sorted(self.dependencies[node]):
                if parent not in remaining:
                    continue
                if parent in visiting:
                    start = stack.index(parent)
                    return stack[start:] + [parent]
                if parent not in visited:
                    found = visit(parent)
                    if found:
                        return found
            stack.pop()
            visiting.remove(node)
            visited.add(node)
            return None
        for node in sorted(remaining):
            if node not in visited:
                found = visit(node)
                if found:
                    return found
        return sorted(remaining)
