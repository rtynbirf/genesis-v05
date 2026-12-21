"""Small, deterministic Intent -> DAG -> Artifact runtime (stdlib only).

This is an executable M1-M4 foundation, not a claim of autonomous media generation.
Operations are explicit registered capabilities; unknown capabilities block planning.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from hashlib import sha256
import json
from pathlib import Path
from typing import Any, Callable


class ContractError(ValueError):
    pass


@dataclass(frozen=True)
class Intent:
    intent_id: str
    objective: str
    required_outputs: list[str]
    acceptance_criteria: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Intent":
        obj = cls(**raw)
        if not obj.intent_id.strip() or not obj.objective.strip() or not obj.required_outputs:
            raise ContractError("intent_id, objective and required_outputs are required")
        return obj


@dataclass(frozen=True)
class Task:
    task_id: str
    capability: str
    depends_on: list[str] = field(default_factory=list)
    inputs: dict[str, Any] = field(default_factory=dict)
    output_type: str = "text"
    required: bool = True


@dataclass
class Artifact:
    artifact_id: str
    artifact_type: str
    content: Any
    content_sha256: str
    producer_task: str
    parents: list[str]


@dataclass
class Run:
    intent_id: str
    states: dict[str, str] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)
    artifacts: dict[str, Artifact] = field(default_factory=dict)
    verdict: str = "NOT_RUN"


Handler = Callable[[Task, dict[str, Artifact]], Any]


class IntentRuntime:
    """Validate, plan, execute and verify a supplied task DAG."""

    def __init__(self, capabilities: dict[str, Handler], artifact_dir: str | Path | None = None):
        self.capabilities = dict(capabilities)
        self.artifact_dir = Path(artifact_dir) if artifact_dir else None

    @staticmethod
    def validate_graph(tasks: list[Task]) -> list[Task]:
        by_id = {t.task_id: t for t in tasks}
        if len(by_id) != len(tasks) or any(not k for k in by_id):
            raise ContractError("task IDs must be unique and non-empty")
        for task in tasks:
            missing = set(task.depends_on) - by_id.keys()
            if missing:
                raise ContractError(f"{task.task_id}: unknown dependencies {sorted(missing)}")
            if task.task_id in task.depends_on:
                raise ContractError(f"{task.task_id}: self dependency")
        indegree = {k: len(set(v.depends_on)) for k, v in by_id.items()}
        children = {k: [] for k in by_id}
        for task in tasks:
            for parent in set(task.depends_on):
                children[parent].append(task.task_id)
        ready = sorted(k for k, n in indegree.items() if n == 0)
        order: list[Task] = []
        while ready:
            current = ready.pop(0)
            order.append(by_id[current])
            for child in sorted(children[current]):
                indegree[child] -= 1
                if indegree[child] == 0:
                    ready.append(child)
                    ready.sort()
        if len(order) != len(tasks):
            raise ContractError("dependency graph contains a cycle")
        return order

    def plan(self, intent: Intent, tasks: list[Task]) -> list[Task]:
        order = self.validate_graph(tasks)
        missing = sorted({t.capability for t in order} - self.capabilities.keys())
        if missing:
            raise ContractError(f"unregistered capabilities: {missing}")
        produced = {t.output_type for t in order}
        if not set(intent.required_outputs).issubset(produced):
            raise ContractError("plan cannot produce all required output types")
        return order

    def execute(self, intent: Intent, tasks: list[Task]) -> Run:
        plan = self.plan(intent, tasks)
        run = Run(intent_id=intent.intent_id)
        outputs: dict[str, Artifact] = {}
        by_id = {t.task_id: t for t in plan}
        for task in plan:
            run.states[task.task_id] = "RUNNING"
            run.events.append({"task_id": task.task_id, "state": "RUNNING"})
            parents = [outputs[p] for p in task.depends_on]
            try:
                value = self.capabilities[task.capability](task, {a.producer_task: a for a in parents})
                encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
                digest = sha256(encoded.encode("utf-8")).hexdigest()
                artifact = Artifact(
                    artifact_id=f"sha256:{digest}", artifact_type=task.output_type,
                    content=value, content_sha256=digest, producer_task=task.task_id,
                    parents=[a.artifact_id for a in parents],
                )
                outputs[task.task_id] = artifact
                run.artifacts[task.task_id] = artifact
                run.states[task.task_id] = "ACCEPTED"
                run.events.append({"task_id": task.task_id, "state": "ACCEPTED", "artifact": artifact.artifact_id})
                if self.artifact_dir:
                    self.artifact_dir.mkdir(parents=True, exist_ok=True)
                    (self.artifact_dir / f"{digest}.json").write_text(
                        json.dumps(asdict(artifact), ensure_ascii=False, indent=2, default=str), encoding="utf-8"
                    )
            except Exception as exc:
                run.states[task.task_id] = "FAILED"
                run.events.append({"task_id": task.task_id, "state": "FAILED", "error": type(exc).__name__, "message": str(exc)})
                for later in plan:
                    if later.task_id not in run.states and task.task_id in self._ancestors(later, by_id):
                        run.states[later.task_id] = "BLOCKED"
                        run.events.append({"task_id": later.task_id, "state": "BLOCKED", "blocked_by": task.task_id})
                run.verdict = "FAIL"
                return run
        run.verdict = self.verify(intent, run)
        return run

    @staticmethod
    def _ancestors(task: Task, by_id: dict[str, Task]) -> set[str]:
        found: set[str] = set()
        stack = list(task.depends_on)
        while stack:
            item = stack.pop()
            if item not in found:
                found.add(item)
                stack.extend(by_id[item].depends_on)
        return found

    @staticmethod
    def verify(intent: Intent, run: Run) -> str:
        if any(state in {"FAILED", "BLOCKED"} for state in run.states.values()):
            return "FAIL"
        types = {a.artifact_type for a in run.artifacts.values()}
        if not set(intent.required_outputs).issubset(types):
            return "PARTIAL"
        for artifact in run.artifacts.values():
            payload = json.dumps(artifact.content, ensure_ascii=False, sort_keys=True, default=str)
            if sha256(payload.encode("utf-8")).hexdigest() != artifact.content_sha256:
                return "FAIL"
        return "PASS"

    @staticmethod
    def run_manifest(intent: Intent, tasks: list[Task], run: Run) -> dict[str, Any]:
        return {
            "intent": asdict(intent),
            "plan": [asdict(t) for t in IntentRuntime.validate_graph(tasks)],
            "states": run.states,
            "events": run.events,
            "artifacts": {k: asdict(v) for k, v in run.artifacts.items()},
            "verdict": run.verdict,
        }
