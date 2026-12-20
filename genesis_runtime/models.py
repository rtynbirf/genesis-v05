from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any
import hashlib, json, time

def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()

@dataclass(frozen=True)
class Intent:
    intent_id: str
    objective: str
    required_outputs: list[str]
    acceptance_criteria: list[str] = field(default_factory=list)
    constraints: dict[str, Any] = field(default_factory=dict)
    def validate(self) -> None:
        if not self.intent_id.strip() or not self.objective.strip():
            raise ValueError("intent_id and objective are required")
        if not self.required_outputs:
            raise ValueError("at least one required output is required")

@dataclass(frozen=True)
class Task:
    task_id: str
    operation: str
    inputs: dict[str, Any] = field(default_factory=dict)
    depends_on: tuple[str, ...] = ()
    output_name: str = ""
    acceptance: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    task_id: str
    name: str
    content: Any
    sha256: str
    created_at: float
    @classmethod
    def create(cls, task_id: str, name: str, content: Any) -> "Artifact":
        return cls("art-" + digest([task_id, name, content])[:16], task_id, name,
                   content, digest(content), time.time())

@dataclass
class RunResult:
    intent_id: str
    status: str
    artifacts: dict[str, Artifact] = field(default_factory=dict)
    task_states: dict[str, str] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)
    plan: list[str] = field(default_factory=list)
    def to_dict(self) -> dict[str, Any]:
        return {"intent_id": self.intent_id, "status": self.status,
                "artifacts": {k: asdict(v) for k, v in self.artifacts.items()},
                "task_states": self.task_states, "errors": self.errors, "plan": self.plan}
