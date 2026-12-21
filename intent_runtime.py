"""Small, deterministic Intent -> Artifact runtime for GENESIS.

stdlib-only, capability-bound, fail-closed.
Durable: journal+fsync, resume, content-addressed store,
parallel frontier waves, concurrent in-wave ThreadPool,
schema gate, per-task timeout, duration_ms,
content-addressed binary blobs (media path).
Phase B (gates): optional gate_registry enables required-gate enforcement
(B2: a registry process cannot run until every gate guarding its transitive
upstream has a valid APPROVED decision artifact), and resume treats non-APPROVED
gate decisions as rework (B3: the gate task re-executes on the rework run).
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
import time
from pathlib import Path
from typing import Any, Callable

from process_registry import ProcessRegistry, validate_gate_decision


class ContractError(ValueError):
    pass


SUPPORTED_INTENT_SCHEMAS = frozenset({"genesis.intent.v1"})
DEFAULT_TASK_TIMEOUT_S = 30.0
BLOB_MARKER = "__genesis_blob__"


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    artifact_type: str
    content: Any
    content_hash: str
    producer_task: str
    parents: tuple[str, ...] = ()
    created_at: str = field(default_factory=_utc)
    verdict: str = "UNVERIFIED"
    blob_relpath: str | None = None
    blob_bytes: int | None = None


@dataclass
class Task:
    task_id: str
    capability: str
    depends_on: list[str] = field(default_factory=list)
    inputs: dict[str, Any] = field(default_factory=dict)
    output_type: str = "json"
    acceptance: dict[str, Any] = field(default_factory=dict)
    fallback_capability: str | None = None
    timeout_s: float = DEFAULT_TASK_TIMEOUT_S
    status: str = "DRAFT"
    attempts: int = 0
    error: str | None = None


@dataclass
class Run:
    intent_id: str
    objective: str
    tasks: dict[str, Task]
    required_outputs: tuple[str, ...] = ()
    artifacts: dict[str, Artifact] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)
    verdict: str = "NOT_RUN"

    def event(self, kind: str, **data: Any) -> None:
        self.events.append({"at": _utc(), "kind": kind, **data})


Handler = Callable[[dict[str, Any], dict[str, Artifact]], Any]


class IntentRuntime:
    def __init__(
        self,
        handlers: dict[str, Handler],
        artifact_store: str | Path | None = None,
        journal_path: str | Path | None = None,
        gate_registry: ProcessRegistry | None = None,
    ):
        self.handlers = dict(handlers)
        self.store = Path(artifact_store) if artifact_store else None
        if self.store:
            self.store.mkdir(parents=True, exist_ok=True)
        self.journal_path = Path(journal_path) if journal_path else None
        if self.journal_path:
            self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        # Optional Phase B profile: when set, processes declared in the registry
        # can only run once every gate guarding their transitive upstream holds
        # a valid APPROVED gate.decision artifact. Without it, behavior is
        # unchanged (direct non-APPROVED gate parents still block dependents).
        self.gate_registry = gate_registry

    def _journal(self, record: dict[str, Any]) -> None:
        if not self.journal_path:
            return
        line = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        with self.journal_path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
            handle.flush()
            try:
                import os

                os.fsync(handle.fileno())
            except OSError:
                pass

    @staticmethod
    def from_intent(intent: dict[str, Any]) -> Run:
        schema = intent.get("schema", "genesis.intent.v1")
        if schema not in SUPPORTED_INTENT_SCHEMAS:
            raise ContractError(f"unsupported intent schema: {schema}")
        required = ("intent_id", "objective", "required_outputs", "tasks")
        missing = [key for key in required if key not in intent]
        if missing:
            raise ContractError(f"missing intent fields: {', '.join(missing)}")
        if not isinstance(intent["tasks"], list) or not intent["tasks"]:
            raise ContractError("tasks must be a non-empty list")
        tasks: dict[str, Task] = {}
        for raw in intent["tasks"]:
            if not isinstance(raw, dict):
                raise ContractError("each task must be an object")
            task = Task(
                task_id=str(raw.get("task_id", "")),
                capability=str(raw.get("capability", "")),
                depends_on=list(raw.get("depends_on", [])),
                inputs=dict(raw.get("inputs", {})),
                output_type=str(raw.get("output_type", "json")),
                acceptance=dict(raw.get("acceptance", {})),
                fallback_capability=raw.get("fallback_capability"),
                timeout_s=float(raw.get("timeout_s", DEFAULT_TASK_TIMEOUT_S)),
            )
            if task.timeout_s <= 0:
                raise ContractError(f"timeout_s must be positive: {task.task_id}")
            if not task.task_id or not task.capability:
                raise ContractError("every task needs task_id and capability")
            if task.task_id in tasks:
                raise ContractError(f"duplicate task_id: {task.task_id}")
            tasks[task.task_id] = task
        outputs = intent["required_outputs"]
        if not isinstance(outputs, list) or not outputs or any(not isinstance(x, str) or not x for x in outputs):
            raise ContractError("required_outputs must be a non-empty list of task IDs")
        unknown_outputs = sorted(set(outputs) - set(tasks))
        if unknown_outputs:
            raise ContractError(f"required output tasks are not defined: {', '.join(unknown_outputs)}")
        run = Run(str(intent["intent_id"]), str(intent["objective"]), tasks, tuple(outputs))
        run.event("INTENT_ACCEPTED", required_outputs=list(run.required_outputs), schema=schema)
        order = IntentRuntime.topological_order(tasks)
        frontiers = IntentRuntime.parallel_frontiers(tasks)
        run.event("PLAN_VALIDATED", topological_order=order, parallel_frontiers=frontiers)
        return run

    @staticmethod
    def topological_order(tasks: dict[str, Task]) -> list[str]:
        indegree = {key: 0 for key in tasks}
        children: dict[str, list[str]] = {key: [] for key in tasks}
        for task in tasks.values():
            for parent in task.depends_on:
                if parent not in tasks:
                    raise ContractError(f"{task.task_id} depends on unknown task {parent}")
                if parent == task.task_id:
                    raise ContractError(f"task cannot depend on itself: {parent}")
                indegree[task.task_id] += 1
                children[parent].append(task.task_id)
        ready = sorted(key for key, degree in indegree.items() if degree == 0)
        order: list[str] = []
        while ready:
            current = ready.pop(0)
            order.append(current)
            for child in sorted(children[current]):
                indegree[child] -= 1
                if indegree[child] == 0:
                    ready.append(child)
                    ready.sort()
        if len(order) != len(tasks):
            cyclic = sorted(key for key, degree in indegree.items() if degree)
            raise ContractError(f"dependency cycle detected: {', '.join(cyclic)}")
        return order

    @staticmethod
    def parallel_frontiers(tasks: dict[str, Task]) -> list[list[str]]:
        remaining = set(IntentRuntime.topological_order(tasks))
        done: set[str] = set()
        waves: list[list[str]] = []
        while remaining:
            wave = sorted(
                tid for tid in remaining if all(dep in done for dep in tasks[tid].depends_on)
            )
            if not wave:
                raise ContractError("unable to form parallel frontier (hidden cycle?)")
            waves.append(wave)
            for tid in wave:
                remaining.remove(tid)
                done.add(tid)
        return waves

    def load_accepted_from_store(self, run: Run) -> int:
        if not self.store or not self.store.exists():
            return 0
        restored = 0
        index_path = self.store / "task_index.json"
        if not index_path.exists():
            return 0
        try:
            index = json.loads(index_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return 0
        if not isinstance(index, dict):
            return 0
        for task_id, artifact_id in index.items():
            if task_id not in run.tasks:
                continue
            path = self.store / f"{artifact_id}.json"
            if not path.exists():
                continue
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            content_hash = str(payload.get("content_hash", ""))
            blob_relpath = payload.get("blob_relpath")
            if blob_relpath:
                blob_path = self.store / str(blob_relpath)
                if not blob_path.exists():
                    continue
                if sha256(blob_path.read_bytes()).hexdigest() != content_hash:
                    continue
            else:
                if content_hash != sha256(_canonical(payload.get("content"))).hexdigest():
                    continue
            if payload.get("producer_task") != task_id:
                continue
            content = payload.get("content")
            if (
                isinstance(content, dict)
                and content.get("kind") == "gate.decision"
                and content.get("decision") != "APPROVED"
            ):
                # Phase B3 rework: a non-APPROVED gate decision is not a final
                # result. Leave the task open so the rework run re-executes it
                # with corrected evidence instead of restoring a dead end.
                run.event(
                    "TASK_REWORK_REQUIRED",
                    task_id=task_id,
                    decision=content.get("decision"),
                )
                self._journal(
                    {
                        "kind": "TASK_REWORK_REQUIRED",
                        "task_id": task_id,
                        "decision": content.get("decision"),
                        "at": _utc(),
                    }
                )
                continue
            artifact = Artifact(
                artifact_id=str(payload["artifact_id"]),
                artifact_type=str(payload.get("artifact_type", "json")),
                content=payload.get("content"),
                content_hash=content_hash,
                producer_task=task_id,
                parents=tuple(payload.get("parents", ())),
                created_at=str(payload.get("created_at", _utc())),
                verdict=str(payload.get("verdict", "PASS")),
                blob_relpath=str(blob_relpath) if blob_relpath else None,
                blob_bytes=payload.get("blob_bytes"),
            )
            run.artifacts[task_id] = artifact
            run.tasks[task_id].status = "ACCEPTED"
            restored += 1
            run.event("TASK_RESUMED", task_id=task_id, artifact_id=artifact.artifact_id)
            self._journal({"kind": "TASK_RESUMED", "task_id": task_id, "artifact_id": artifact.artifact_id, "at": _utc()})
        return restored

    def execute(self, run: Run, resume: bool = True, max_workers: int = 8) -> Run:
        if resume:
            self.load_accepted_from_store(run)
        waves = self.parallel_frontiers(run.tasks)
        self._journal({"kind": "RUN_STARTED", "intent_id": run.intent_id, "waves": waves, "at": _utc()})
        run.event("RUN_STARTED", parallel_frontiers=waves)

        for wave_index, wave in enumerate(waves):
            run.event("WAVE_STARTED", wave_index=wave_index, task_ids=list(wave))
            self._journal({"kind": "WAVE_STARTED", "wave_index": wave_index, "task_ids": list(wave), "at": _utc()})

            to_run: list[str] = []
            for task_id in wave:
                task = run.tasks[task_id]
                if task.status == "ACCEPTED" and task_id in run.artifacts:
                    run.event("TASK_SKIPPED_RESUME", task_id=task_id)
                    continue
                if any(run.tasks[parent].status != "ACCEPTED" for parent in task.depends_on):
                    task.status = "BLOCKED"
                    run.event("TASK_BLOCKED", task_id=task_id, reason="dependency_not_accepted")
                    self._journal({"kind": "TASK_BLOCKED", "task_id": task_id, "at": _utc()})
                    continue
                gate_block = None
                for parent in task.depends_on:
                    art = run.artifacts.get(parent)
                    if not art or not isinstance(art.content, dict):
                        continue
                    if art.content.get("kind") == "gate.decision" and art.content.get("decision") != "APPROVED":
                        gate_block = parent
                        break
                if gate_block is not None:
                    task.status = "BLOCKED"
                    run.event(
                        "TASK_BLOCKED",
                        task_id=task_id,
                        reason="gate_not_approved",
                        gate_task=gate_block,
                        decision=run.artifacts[gate_block].content.get("decision"),
                    )
                    self._journal(
                        {
                            "kind": "TASK_BLOCKED",
                            "task_id": task_id,
                            "reason": "gate_not_approved",
                            "gate_task": gate_block,
                            "at": _utc(),
                        }
                    )
                    continue
                gate_guard = self._required_gate_block(run, task_id)
                if gate_guard is not None:
                    reason, gate_id = gate_guard
                    task.status = "BLOCKED"
                    run.event(
                        "TASK_BLOCKED",
                        task_id=task_id,
                        reason=reason,
                        gate_id=gate_id,
                    )
                    self._journal(
                        {
                            "kind": "TASK_BLOCKED",
                            "task_id": task_id,
                            "reason": reason,
                            "gate_id": gate_id,
                            "at": _utc(),
                        }
                    )
                    continue
                to_run.append(task_id)

            if not to_run:
                run.event("WAVE_FINISHED", wave_index=wave_index, ran=[])
                continue

            workers = max(1, min(max_workers, len(to_run)))
            results: dict[str, dict[str, Any]] = {}
            with ThreadPoolExecutor(max_workers=workers) as pool:
                future_map = {
                    task_id: pool.submit(self._compute_task, run, task_id) for task_id in to_run
                }
                for task_id in to_run:
                    fut = future_map[task_id]
                    timeout = run.tasks[task_id].timeout_s
                    t0 = time.perf_counter()
                    try:
                        payload = fut.result(timeout=timeout)
                        payload["duration_ms"] = int((time.perf_counter() - t0) * 1000)
                        results[task_id] = payload
                    except TimeoutError:
                        fut.cancel()
                        results[task_id] = {
                            "ok": False,
                            "error": f"task timeout after {timeout}s",
                            "recovered": False,
                            "duration_ms": int((time.perf_counter() - t0) * 1000),
                        }
                    except Exception as exc:
                        results[task_id] = {
                            "ok": False,
                            "error": f"{type(exc).__name__}: {exc}",
                            "recovered": False,
                            "duration_ms": int((time.perf_counter() - t0) * 1000),
                        }

            for task_id in sorted(results):
                self._apply_task_result(run, task_id, results[task_id])

            run.event("WAVE_FINISHED", wave_index=wave_index, ran=sorted(to_run))
            self._journal({"kind": "WAVE_FINISHED", "wave_index": wave_index, "ran": sorted(to_run), "at": _utc()})

        missing_outputs = [
            key
            for key in run.required_outputs
            if key not in run.artifacts or run.tasks[key].status != "ACCEPTED"
        ]
        run.verdict = "PASS" if not missing_outputs else "PARTIAL"
        run.event(
            "OUTPUTS_VERIFIED" if not missing_outputs else "OUTPUTS_MISSING",
            required_outputs=list(run.required_outputs),
            missing=missing_outputs,
        )
        run.event("RUN_FINISHED", verdict=run.verdict)
        self._journal({"kind": "RUN_FINISHED", "intent_id": run.intent_id, "verdict": run.verdict, "at": _utc()})
        return run

    def _required_gate_block(self, run: Run, task_id: str) -> tuple[str, str] | None:
        """Phase B2: fail-closed required-gate check for registry processes.

        A gate guards a task when every process producing that gate's evidence
        is inside the task's transitive upstream (plan-derived, so joint phase
        gates like G05 never deadlock the processes they cover). The gate must
        then hold a structurally valid APPROVED decision artifact; a malformed
        record blocks instead of silently passing.
        """
        registry = self.gate_registry
        if registry is None or task_id not in registry.processes:
            return None
        producers: dict[str, set[str]] = {}
        for tid, proc in registry.processes.items():
            if tid not in run.tasks:
                continue
            for output in proc.outputs:
                for gate_id, gate in registry.gates.items():
                    if output in gate.evidence:
                        producers.setdefault(gate_id, set()).add(tid)
        upstream: set[str] = set()
        stack = [task_id]
        while stack:
            current = stack.pop()
            for parent in run.tasks[current].depends_on:
                if parent not in upstream:
                    upstream.add(parent)
                    stack.append(parent)
        for gate_id in sorted(registry.gates):
            sources = producers.get(gate_id)
            if not sources or not sources <= upstream:
                continue
            satisfied = False
            for artifact in run.artifacts.values():
                content = artifact.content
                if not (
                    isinstance(content, dict)
                    and content.get("kind") == "gate.decision"
                    and content.get("gate_id") == gate_id
                ):
                    continue
                try:
                    validate_gate_decision(content, registry)
                except Exception:
                    return ("gate_record_invalid", gate_id)
                if content.get("decision") == "APPROVED":
                    satisfied = True
                    break
            if not satisfied:
                return ("required_gate_missing", gate_id)
        return None

    def _compute_task(self, run: Run, task_id: str) -> dict[str, Any]:
        task = run.tasks[task_id]
        parents = {parent: run.artifacts[parent] for parent in task.depends_on}
        handler_name = task.capability
        handler = self.handlers.get(handler_name)
        if handler is None:
            return {"ok": False, "error": f"unregistered capability: {handler_name}", "recovered": False}
        try:
            content = handler(dict(task.inputs), parents)
            blob_bytes = None
            meta: Any = content
            if isinstance(content, dict) and BLOB_MARKER in content:
                raw = content[BLOB_MARKER]
                if not isinstance(raw, (bytes, bytearray)):
                    raise ContractError("blob payload must be bytes")
                blob_bytes = bytes(raw)
                meta = content.get("meta", {})
                self._verify_task_output(task, meta)
                digest = sha256(blob_bytes).hexdigest()
            else:
                self._verify_task_output(task, content)
                digest = sha256(_canonical(content)).hexdigest()
            return {
                "ok": True,
                "recovered": False,
                "capability": handler_name,
                "content": meta,
                "digest": digest,
                "output_type": task.output_type,
                "parent_ids": tuple(a.artifact_id for a in parents.values()),
                "blob_bytes": blob_bytes,
            }
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            if task.fallback_capability and task.fallback_capability in self.handlers:
                fallback = task.fallback_capability
                try:
                    content = self.handlers[fallback](dict(task.inputs), parents)
                    blob_bytes = None
                    meta = content
                    if isinstance(content, dict) and BLOB_MARKER in content:
                        raw = content[BLOB_MARKER]
                        if not isinstance(raw, (bytes, bytearray)):
                            raise ContractError("blob payload must be bytes")
                        blob_bytes = bytes(raw)
                        meta = content.get("meta", {})
                        self._verify_task_output(task, meta)
                        digest = sha256(blob_bytes).hexdigest()
                    else:
                        self._verify_task_output(task, content)
                        digest = sha256(_canonical(content)).hexdigest()
                    return {
                        "ok": True,
                        "recovered": True,
                        "from_capability": handler_name,
                        "capability": fallback,
                        "content": meta,
                        "digest": digest,
                        "output_type": task.output_type,
                        "parent_ids": tuple(a.artifact_id for a in parents.values()),
                        "blob_bytes": blob_bytes,
                    }
                except Exception as recovery_error:
                    error += f"; fallback failed: {type(recovery_error).__name__}: {recovery_error}"
            return {"ok": False, "error": error, "recovered": False}

    def _apply_task_result(self, run: Run, task_id: str, result: dict[str, Any]) -> None:
        task = run.tasks[task_id]
        task.attempts += 1
        if result.get("recovered"):
            task.attempts += 1
            run.event(
                "RECOVERY_SELECTED",
                task_id=task_id,
                from_capability=result.get("from_capability"),
                to_capability=result.get("capability"),
            )
        if not result.get("ok"):
            task.status = "FAILED"
            task.error = str(result.get("error", "unknown failure"))
            run.event(
                "TASK_FAILED",
                task_id=task_id,
                error=task.error,
                duration_ms=result.get("duration_ms"),
            )
            self._journal({"kind": "TASK_FAILED", "task_id": task_id, "error": task.error, "at": _utc()})
            return

        digest = result["digest"]
        artifact_id = f"art-{digest[:16]}"
        blob = result.get("blob_bytes")
        blob_relpath = None
        blob_len = None
        if blob is not None:
            blob_relpath = self._write_blob(digest, blob)
            blob_len = len(blob)
        artifact = Artifact(
            artifact_id=artifact_id,
            artifact_type=result["output_type"],
            content=result["content"],
            content_hash=digest,
            producer_task=task_id,
            parents=tuple(result["parent_ids"]),
            verdict="PASS",
            blob_relpath=blob_relpath,
            blob_bytes=blob_len,
        )
        run.artifacts[task_id] = artifact
        self._persist(artifact, task_id)
        task.status = "ACCEPTED"
        task.error = None
        kind = "TASK_RECOVERED" if result.get("recovered") else "TASK_ACCEPTED"
        run.event(
            kind,
            task_id=task_id,
            artifact_id=artifact_id,
            sha256=digest,
            capability=result.get("capability"),
            duration_ms=result.get("duration_ms"),
        )
        self._journal({"kind": kind, "task_id": task_id, "artifact_id": artifact_id, "sha256": digest, "at": _utc()})

    @staticmethod
    def _verify_task_output(task: Task, content: Any) -> None:
        rules = task.acceptance
        if rules.get("type") == "object" and not isinstance(content, dict):
            raise ContractError("output must be an object")
        if rules.get("type") == "string" and not isinstance(content, str):
            raise ContractError("output must be a string")
        if rules.get("required_keys"):
            if not isinstance(content, dict):
                raise ContractError("required_keys needs object output")
            missing = sorted(set(rules["required_keys"]) - set(content))
            if missing:
                raise ContractError(f"output missing required keys: {', '.join(missing)}")
        if "equals" in rules and content != rules["equals"]:
            raise ContractError("output does not match required value")

    def _write_blob(self, digest: str, data: bytes) -> str:
        if not self.store:
            raise ContractError("blob requires artifact_store")
        rel = f"blobs/{digest[:2]}/{digest}"
        path = self.store / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            if path.read_bytes() == data:
                return rel
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
        return rel

    def _persist(self, artifact: Artifact, task_id: str) -> None:
        if not self.store:
            return
        path = self.store / f"{artifact.artifact_id}.json"
        payload = asdict(artifact)
        if path.exists():
            existing = json.loads(path.read_text(encoding="utf-8"))
            if existing.get("content_hash") != artifact.content_hash:
                raise ContractError(f"artifact identity collision: {artifact.artifact_id}")
        else:
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        index_path = self.store / "task_index.json"
        index: dict[str, str] = {}
        if index_path.exists():
            try:
                loaded = json.loads(index_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    index = {str(k): str(v) for k, v in loaded.items()}
            except (json.JSONDecodeError, OSError):
                index = {}
        index[task_id] = artifact.artifact_id
        tmp = index_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        tmp.replace(index_path)

    @staticmethod
    def report(run: Run) -> dict[str, Any]:
        return {
            "intent_id": run.intent_id,
            "objective": run.objective,
            "verdict": run.verdict,
            "required_outputs": list(run.required_outputs),
            "tasks": {
                key: {"status": task.status, "attempts": task.attempts, "error": task.error}
                for key, task in run.tasks.items()
            },
            "artifacts": {key: asdict(value) for key, value in run.artifacts.items()},
            "events": run.events,
        }


def builtin_handlers() -> dict[str, Handler]:
    def emit(inputs: dict[str, Any], _parents: dict[str, Artifact]) -> Any:
        if "value" not in inputs:
            raise ContractError("emit requires inputs.value")
        return inputs["value"]

    def merge(inputs: dict[str, Any], parents: dict[str, Artifact]) -> Any:
        result = {key: artifact.content for key, artifact in sorted(parents.items())}
        result.update(inputs.get("values", {}))
        return result

    def format_manifest(inputs: dict[str, Any], parents: dict[str, Artifact]) -> Any:
        return {
            "title": inputs.get("title", "Untitled"),
            "sections": [artifact.content for _, artifact in sorted(parents.items())],
        }

    def emit_blob(inputs: dict[str, Any], _parents: dict[str, Artifact]) -> Any:
        data = inputs.get("bytes")
        if data is None:
            text = inputs.get("text")
            if text is None:
                raise ContractError("emit_blob requires inputs.bytes or inputs.text")
            data = str(text).encode("utf-8")
        if isinstance(data, str):
            data = data.encode("utf-8")
        if not isinstance(data, (bytes, bytearray)):
            raise ContractError("emit_blob bytes must be bytes-like")
        return {BLOB_MARKER: bytes(data), "meta": {"label": inputs.get("label", "blob"), "size": len(data)}}

    def charter(inputs: dict[str, Any], _parents: dict[str, Artifact]) -> Any:
        """Structured project charter (CORE DEV.charter)."""
        title = inputs.get("title")
        if not title:
            raise ContractError("charter requires inputs.title")
        return {
            "kind": "project_charter",
            "title": str(title),
            "objective": str(inputs.get("objective", "")),
            "audience": str(inputs.get("audience", "")),
            "format": str(inputs.get("format", "")),
            "constraints": list(inputs.get("constraints", [])),
        }

    def story(inputs: dict[str, Any], parents: dict[str, Artifact]) -> Any:
        """Structured story package (CORE DEV.story): logline + beats."""
        logline = inputs.get("logline")
        if not logline:
            raise ContractError("story requires inputs.logline")
        beats = inputs.get("beats")
        if not isinstance(beats, list) or not beats:
            raise ContractError("story requires non-empty inputs.beats list")
        clean_beats = []
        for i, beat in enumerate(beats):
            if isinstance(beat, str):
                clean_beats.append({"id": f"B{i+1:02d}", "text": beat})
            elif isinstance(beat, dict) and beat.get("text"):
                clean_beats.append(
                    {"id": str(beat.get("id", f"B{i+1:02d}")), "text": str(beat["text"])}
                )
            else:
                raise ContractError(f"invalid beat at index {i}")
        parent_charter = None
        for art in parents.values():
            if isinstance(art.content, dict) and art.content.get("kind") == "project_charter":
                parent_charter = art.content_hash
                break
        return {
            "kind": "story_package",
            "logline": str(logline),
            "beats": clean_beats,
            "theme": str(inputs.get("theme", "")),
            "audience": str(inputs.get("audience", "")),
            "parent_charter_hash": parent_charter,
        }

    from gate_capability import gate_decide
    from previs_capability import storyboard, animatic
    from previs_qc import previs_qc
    from qc_capability import master_package, qc_report

    return {
        "core.emit": emit,
        "core.merge": merge,
        "core.manifest": format_manifest,
        "core.emit_blob": emit_blob,
        "core.gate_decide": gate_decide,
        "core.charter": charter,
        "core.story": story,
        "core.storyboard": storyboard,
        "core.animatic": animatic,
        "core.previs_qc": previs_qc,
        "core.master": master_package,
        "core.qc_report": qc_report,
    }


def run_file(
    intent_path: str,
    output_path: str,
    artifact_store: str = ".genesis-artifacts",
    journal_path: str = ".genesis-artifacts/journal.jsonl",
) -> dict[str, Any]:
    intent = json.loads(Path(intent_path).read_text(encoding="utf-8"))
    runtime = IntentRuntime(builtin_handlers(), artifact_store, journal_path)
    run = runtime.execute(runtime.from_intent(intent), resume=True)
    report = runtime.report(run)
    Path(output_path).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="GENESIS bounded Intent -> Artifact runtime")
    parser.add_argument("intent", help="path to intent JSON")
    parser.add_argument("--out", default="genesis-run.json", help="execution report path")
    parser.add_argument("--artifacts", default=".genesis-artifacts", help="immutable artifact directory")
    parser.add_argument("--journal", default=".genesis-artifacts/journal.jsonl", help="append-only journal path")
    args = parser.parse_args()
    result = run_file(args.intent, args.out, args.artifacts, args.journal)
    print(
        json.dumps(
            {
                "intent_id": result["intent_id"],
                "verdict": result["verdict"],
                "tasks": result["tasks"],
                "report": args.out,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    raise SystemExit(0 if result["verdict"] == "PASS" else 2)
