"""Small explicit action registry for the first local GENESIS executor."""
import hashlib
from pathlib import Path


def build_handlers(workspace):
    root = Path(workspace).resolve()
    root.mkdir(parents=True, exist_ok=True)

    def write_text(operation, prior_results):
        params = operation.get("parameters", {})
        relative = params.get("path")
        value = params.get("content")
        if not isinstance(relative, str) or not relative:
            raise ValueError("write_text requires parameters.path")
        if not isinstance(value, str):
            raise ValueError("write_text requires string parameters.content")
        target = (root / relative).resolve()
        if target != root and root not in target.parents:
            raise ValueError("artifact path escapes execution workspace")
        target.parent.mkdir(parents=True, exist_ok=True)
        data = value.encode("utf-8")
        with target.open("xb") as stream:
            stream.write(data)
            stream.flush()
        return {
            "artifact_path": str(target),
            "artifact_sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data),
            "kind": "text/plain; charset=utf-8",
        }

    return {"write_text": write_text}


def handlers_for_plan(plan, workspace):
    available = build_handlers(workspace)
    required = {row.get("action") for row in plan.get("operations", [])}
    if None in required or "" in required:
        raise ValueError("every executable operation must declare an action")
    unknown = sorted(required - set(available))
    if unknown:
        raise ValueError(f"unsupported action(s): {unknown}")
    return {row["id"]: available[row["action"]] for row in plan["operations"]}
