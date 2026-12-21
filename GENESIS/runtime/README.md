# GENESIS Intent Runtime — MVP

This package implements the first executable slice of the universal result-generation engine:
structured Intent → validated dependency DAG → registered capability execution → immutable
content-addressed artifacts → evidence-based PASS/FAIL verdict.

## Run

From the repository root:

```bash
python -m unittest discover -s tests -p 'test_intent_engine.py' -v
```

## Minimal use

```python
from GENESIS.runtime.intent_engine import Intent, IntentRuntime, Task

def make_board(task, parents):
    return {"title": task.inputs["title"], "source_count": len(parents)}

intent = Intent("pilot-001", "make a storyboard", ["storyboard"])
tasks = [
    Task("brief", "prepare_brief", output_type="brief", inputs={"title": "Pilot"}),
    Task("board", "make_board", depends_on=["brief"], output_type="storyboard"),
]
runtime = IntentRuntime({"prepare_brief": lambda task, parents: task.inputs,
                         "make_board": make_board}, artifact_dir="artifacts")
run = runtime.execute(intent, tasks)
assert run.verdict == "PASS"
```

## Guarantees in this increment

- deterministic topological ordering;
- rejection of duplicate IDs, missing dependencies, cycles and unregistered capabilities;
- execution only through explicitly registered handlers;
- parent-artifact provenance and SHA-256 content identity;
- persisted artifact records and event trace;
- failed task blocks descendants; independent completed work remains recorded;
- PASS requires all requested output types and successful hash revalidation.

## Explicitly not implemented yet

Parallel worker pool, persistent resume/leases, external media adapters, independent quality
rubrics, dynamic recovery/replanning, and learning proposals. The runtime does not pretend
these exist. This MVP is a testable execution kernel to extend in subsequent increments.
