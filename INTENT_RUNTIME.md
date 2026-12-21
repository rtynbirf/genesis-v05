# GENESIS Intent Runtime — first executable slice

This is an additive runtime slice, not a claim that the universal production factory is complete.

## Run

```bash
python3 -m unittest -v test_intent_runtime.py
python3 intent_runtime.py examples/intent_minimal.json --out run-report.json
```

Exit code 0 means every declared task was accepted. Exit code 2 means the run is PARTIAL.
Artifacts are content-addressed JSON records in `.genesis-artifacts/`; the report contains
task states, hashes, lineage, and an append-only event trace for this run.

## Implemented

- Intent contract validation and deterministic DAG topological sorting.
- Cycle and missing-dependency rejection before execution.
- Capability registry: only explicitly registered Python handlers can execute.
- Dependency-aware execution; failed parents block descendants.
- Per-task output acceptance checks.
- Content-addressed artifact records with producer and parent lineage.
- One explicitly declared fallback capability; recovery is recorded as a new event.
- Machine-readable run report and non-zero exit on incomplete execution.

## Deliberate boundaries

- Built-ins are safe reference/mock operations, not image/video generation.
- No arbitrary shell, Python, network, or model-generated code execution.
- No distributed worker leases, concurrency, persistent run-resume, external asset adapters,
  media rendering, or human approval UI yet.
- ``required_outputs` must name existing task IDs and every required output must finish ACCEPTED;
  otherwise the run verdict is PARTIAL. Semantic artifact reuse remains a later increment.

## Adapter contract

Register a handler as `capability_name: (inputs, parent_artifacts) -> output`.
A real adapter should invoke a bounded provider/tool, return a structured artifact payload,
and leave independent verification to a separate capability. Never register arbitrary
LLM-produced source as an executable handler.
