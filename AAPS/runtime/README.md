# AAPS bounded execution runtime — MVP

This package is an isolated execution slice for the universal result-generation
engine. It consumes an explicit, versioned execution plan and invokes only
capabilities registered by the host application.

## Run

```bash
python -m unittest AAPS.runtime.test_engine -v
```

## Contract

- Input schema: `aaps.execution-plan.v1`
- Every task declares a unique ID, registered capability and dependencies.
- Cycles and unknown dependencies are rejected before execution.
- A task runs only after all dependencies have accepted artifacts.
- Optional named verifiers must pass before an artifact is accepted.
- Artifacts carry deterministic SHA-256 content identity.
- Events record the plan, task starts, failures, accepted artifacts and run result.

## Explicit limitations

This MVP is not yet a durable distributed scheduler. Its event trace is in-memory,
execution is sequential, and recovery/replay, persistent artifact storage, resource
leases, external worker adapters and natural-language intent decomposition are
not implemented. It never executes shell commands or publishes/releases media.
It is intentionally outside `GENESIS/production/apo-chemu/` and does not change
the project's production freeze.

The next integration step is to replace local topological ordering with the
approved COMMONS taskgraph adapter while preserving this execution contract.
