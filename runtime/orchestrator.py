"""Bounded wave orchestrator. Execution is explicit and handlers are injected by the host."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json


class OrchestrationError(ValueError):
    pass


class Orchestrator:
    def __init__(self, handlers, max_workers=4):
        if max_workers < 1:
            raise ValueError("max_workers must be positive")
        self.handlers = dict(handlers)
        self.max_workers = max_workers

    def execute(self, plan):
        if plan.get("schema") != "genesis.executable-plan.v1":
            raise OrchestrationError("unsupported plan schema")
        if plan.get("plan_state") != "READY_FOR_ORCHESTRATION":
            raise OrchestrationError("blocked or invalid plan cannot execute")
        if plan.get("execution_claim") != "NONE":
            raise OrchestrationError("plan must not claim prior execution")
        operations = {row["id"]: row for row in plan.get("operations", [])}
        waves = plan.get("parallel_waves", [])
        flattened = [item for wave in waves for item in wave]
        if len(flattened) != len(set(flattened)) or set(flattened) != set(operations):
            raise OrchestrationError("parallel waves must cover each operation exactly once")
        results = {}
        for wave_index, wave in enumerate(waves):
            for operation_id in wave:
                op = operations[operation_id]
                if not set(op.get("depends_on", [])).issubset(results):
                    raise OrchestrationError(f"dependencies not completed for {operation_id}")
                if operation_id not in self.handlers:
                    results[operation_id] = {"state": "BLOCKED", "reason": "NO_HANDLER"}
            runnable = [operation_id for operation_id in wave
                        if operation_id not in results]
            if runnable:
                with ThreadPoolExecutor(max_workers=min(self.max_workers, len(runnable))) as pool:
                    futures = {pool.submit(self.handlers[op_id], operations[op_id], dict(results)): op_id
                               for op_id in runnable}
                    wave_results = {}
                    for future in as_completed(futures):
                        op_id = futures[future]
                        try:
                            value = future.result()
                            encoded = json.dumps(value, sort_keys=True, ensure_ascii=False,
                                                 separators=(",", ":"), default=str)
                            wave_results[op_id] = {
                                "state": "COMPLETED",
                                "result": value,
                                "result_sha256": hashlib.sha256(encoded.encode()).hexdigest(),
                            }
                        except Exception as exc:
                            wave_results[op_id] = {
                                "state": "FAILED",
                                "error_type": type(exc).__name__,
                                "error": str(exc),
                            }
                    results.update(wave_results)
            if any(row["state"] != "COMPLETED" for row in results.values()):
                # Do not start downstream waves after a failed or unavailable handler.
                break
        accepted = len(results) == len(operations) and all(
            row["state"] == "COMPLETED" for row in results.values())
        return {
            "schema": "genesis.execution-report.v1",
            "plan_sha256": plan.get("plan_sha256"),
            "execution_state": "COMPLETED" if accepted else "INCOMPLETE",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "completed_operation_ids": sorted(k for k, v in results.items()
                                               if v["state"] == "COMPLETED"),
            "operation_results": results,
            "acceptance_claim": "NONE",
        }
