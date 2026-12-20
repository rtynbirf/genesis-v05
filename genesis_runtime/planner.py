from __future__ import annotations
from dataclasses import dataclass
from .models import Intent, Task

class PlanError(ValueError):
    pass

@dataclass(frozen=True)
class Plan:
    ordered_tasks: tuple[Task, ...]
    frontiers: tuple[tuple[str, ...], ...]
    def as_dict(self):
        return {"ordered_tasks": [t.task_id for t in self.ordered_tasks],
                "frontiers": [list(x) for x in self.frontiers]}

def build_plan(intent: Intent, tasks: list[Task]) -> Plan:
    intent.validate()
    by_id = {t.task_id: t for t in tasks}
    if len(by_id) != len(tasks):
        raise PlanError("duplicate task_id")
    if not tasks:
        raise PlanError("plan has no tasks")
    for task in tasks:
        if not task.task_id or not task.operation:
            raise PlanError("task_id and operation are required")
        missing = set(task.depends_on) - set(by_id)
        if missing:
            raise PlanError(f"{task.task_id}: unknown dependencies {sorted(missing)}")
        if task.task_id in task.depends_on:
            raise PlanError(f"{task.task_id}: self dependency")
    remaining, complete, ordered, frontiers = set(by_id), set(), [], []
    while remaining:
        ready = tuple(sorted(tid for tid in remaining if set(by_id[tid].depends_on) <= complete))
        if not ready:
            raise PlanError(f"dependency cycle among {sorted(remaining)}")
        frontiers.append(ready)
        for tid in ready:
            ordered.append(by_id[tid]); remaining.remove(tid); complete.add(tid)
    produced = {t.output_name or t.task_id for t in tasks}
    missing_outputs = set(intent.required_outputs) - produced
    if missing_outputs:
        raise PlanError(f"required outputs have no producer: {sorted(missing_outputs)}")
    return Plan(tuple(ordered), tuple(frontiers))
