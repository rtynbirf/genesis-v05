# AAPS Runtime Prototype (isolated)

This package is an executable experiment for the orchestration layer. It is not
the production renderer and does not change GENESIS or any episode assets.

## What is implemented

- validated, acyclic task DAG;
- parallel execution of independent tasks;
- explicit handler registry (no shell commands or arbitrary code from run specs);
- append-only JSONL event journal with fsync;
- resumability after process restart;
- artifact hashing and tamper/missing-file detection;
- dependency failure propagation and downstream blocking;
- path-traversal protection.

## Contract

A run document uses `schema_version: aaps.run.v1`. Every task has a unique
`id`, a registered `handler`, optional JSON `inputs`, and optional
`depends_on` task IDs. A handler receives the input object and workspace path,
then returns `{relative/path: bytes}`.

Example:

```python
spec = {
  "schema_version": "aaps.run.v1",
  "tasks": [
    {"id": "storyboard", "handler": "storyboard.generate", "inputs": {"episode": "EP001"}},
    {"id": "animatic", "handler": "animatic.build", "depends_on": ["storyboard"]}
  ]
}
```

The runner itself does not decide whether an artifact is creatively approved.
Approval, rights, safety, scientific review, and release remain external gates
owned by the corresponding systems. A successful technical run is not a release.

## Test

```bash
python -m unittest AAPS.runtime.test_dag_runner -v
```

## Explicitly not implemented

No media-generation adapter, no render-farm integration, no self-modifying code,
no automatic creative sign-off, no publication, and no integration with the
PAUSED «А ПОЧЕМУ?» production state. These are separate capability integrations.
