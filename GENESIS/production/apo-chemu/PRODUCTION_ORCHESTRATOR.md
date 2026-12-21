# Production DAG dispatcher

This is the execution layer between an episode intent/production plan and the
existing media executors. It does not replace `real_video_engine.py`, G0–G7,
the production registry, or the human acceptance rules.

## Commands

From the repository root:

```bash
python3 GENESIS/production/apo-chemu/production_orchestrator.py \
  GENESIS/production/apo-chemu/plans/example.plan.json --plan-only

python3 GENESIS/production/apo-chemu/production_orchestrator.py \
  GENESIS/production/apo-chemu/plans/example.plan.json
```

The first command validates the DAG and prints a deterministic topological order.
The second executes ready nodes, stores run state in `.genesis/run.json`, and
records SHA-256/size for every declared output.

Execution is refused when `PRODUCTION_PIPELINE.json` indicates a project-wide
pause or any product has suspended release authorization. `--plan-only` remains
available during a pause. This dispatcher cannot create a human sign-off or
change a gate status.

## Plan contract

```json
{
  "schema": "genesis-production-plan",
  "plan_id": "episode-build-001",
  "tasks": [
    {
      "id": "art",
      "depends_on": [],
      "command": ["python3", "scripts/generate_art.py", "--episode", "episode.json"],
      "outputs": ["work/art/manifest.json"],
      "timeout_sec": 1800
    },
    {
      "id": "assembly",
      "depends_on": ["art"],
      "command": ["python3", "scripts/assemble.py", "--episode", "episode.json"],
      "outputs": ["work/master.mp4"],
      "timeout_sec": 7200
    }
  ]
}
```

Commands are argv arrays (never shell strings). Output paths must stay inside the
workspace and must exist as non-empty files. A task is successful only when its
process exits zero and every declared output can be hashed. Dependencies block
downstream tasks on failure. The run ledger is resumable: successful nodes are
not rerun on a subsequent invocation.

## Current boundary

This first executable slice supplies deterministic DAG validation/scheduling,
process isolation, output verification, resumable state, and freeze enforcement.
It does not yet infer a plan from natural-language intent, dispatch remote agents,
or autonomously alter G0–G7. Those capabilities must be added as adapters around
this contract, not by weakening the evidence and approval rules.
