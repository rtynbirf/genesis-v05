from __future__ import annotations
import json, os, tempfile
from pathlib import Path
from typing import Any, Callable
from .models import Intent, Task, Artifact, RunResult, digest
from .planner import build_plan

Handler = Callable[[dict[str, Any], dict[str, Artifact]], Any]
class ExecutionError(RuntimeError):
    pass

class Executor:
    def __init__(self, handlers: dict[str, Handler], state_dir: str | Path = ".genesis-state"):
        self.handlers, self.state_dir = dict(handlers), Path(state_dir)

    def _event(self, run_id: str, event: dict[str, Any]) -> None:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        with (self.state_dir / f"{run_id}.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")

    def execute(self, intent: Intent, tasks: list[Task]) -> RunResult:
        plan = build_plan(intent, tasks)
        run_id = digest({"intent": intent.intent_id, "tasks": [
            {"task_id": t.task_id, "operation": t.operation, "inputs": t.inputs,
             "depends_on": list(t.depends_on), "output_name": t.output_name,
             "acceptance": t.acceptance} for t in tasks]})[:20]
        result = RunResult(intent.intent_id, "RUNNING", plan=[t.task_id for t in plan.ordered_tasks])
        for task in plan.ordered_tasks:
            self._event(run_id, {"event": "TASK_STARTED", "task_id": task.task_id})
            result.task_states[task.task_id] = "RUNNING"
            handler = self.handlers.get(task.operation)
            if handler is None:
                result.task_states[task.task_id] = "BLOCKED"
                result.errors[task.task_id] = f"unregistered operation: {task.operation}"
                self._event(run_id, {"event": "TASK_BLOCKED", "task_id": task.task_id,
                                     "reason": result.errors[task.task_id]})
                result.status = "BLOCKED"
                return result
            try:
                deps = {dep: result.artifacts[dep] for dep in task.depends_on}
                value = handler(dict(task.inputs), deps)
                if task.acceptance.get("non_empty") and value in (None, "", [], {}):
                    raise ExecutionError("acceptance failed: output is empty")
                artifact = Artifact.create(task.task_id, task.output_name or task.task_id, value)
                result.artifacts[task.task_id] = artifact
                result.task_states[task.task_id] = "ACCEPTED"
                self._event(run_id, {"event": "TASK_ACCEPTED", "task_id": task.task_id,
                                     "artifact_id": artifact.artifact_id, "sha256": artifact.sha256})
            except Exception as exc:
                result.task_states[task.task_id] = "FAILED"
                result.errors[task.task_id] = f"{type(exc).__name__}: {exc}"
                self._event(run_id, {"event": "TASK_FAILED", "task_id": task.task_id,
                                     "reason": result.errors[task.task_id]})
                result.status = "FAILED"
                return result
        result.status = "ACCEPTED"
        self._event(run_id, {"event": "RUN_ACCEPTED", "intent_id": intent.intent_id,
                             "artifacts": {k: v.sha256 for k, v in result.artifacts.items()}})
        return result

def write_manifest(result: RunResult, path: str | Path) -> None:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True)
    fd, temporary = tempfile.mkstemp(prefix=target.name, dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream: stream.write(payload + "\n")
        os.replace(temporary, target)
    except Exception:
        try: os.unlink(temporary)
        except OSError: pass
        raise
