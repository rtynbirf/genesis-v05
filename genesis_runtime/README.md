# GENESIS Runtime MVP

An isolated executable intent-to-artifact layer over GENESIS v0.5. Existing engine, MetaOperator, Reconcile, Witness, and the domain production pipeline are not modified.

## Tests

    python3 -m unittest discover -s tests -v

## Minimal use

    from genesis_runtime import Intent, Task, Executor
    intent = Intent("episode-001", "produce a storyboard", ["storyboard"])
    tasks = [
        Task("outline", "outline", {"brief": "..."}, output_name="outline"),
        Task("storyboard", "storyboard", {}, ("outline",), "storyboard"),
    ]
    handlers = {
        "outline": lambda inputs, deps: {"beats": ["setup", "discovery", "resolution"]},
        "storyboard": lambda inputs, deps: {"frames": deps["outline"].content["beats"]},
    }
    result = Executor(handlers).execute(intent, tasks)
    assert result.status == "ACCEPTED"

## Implemented guarantees

- Validates unique task IDs, dependencies, cycles, and required output producers before execution.
- Computes deterministic topological order and independent execution frontiers.
- Executes only registered operations; unknown operations are BLOCKED.
- Creates content-addressed artifact identities and SHA-256 provenance.
- Records task transitions in an append-only JSONL event journal.
- Returns ACCEPTED only after all planned tasks complete.

## Deliberate limits

This increment is a sequential deterministic executor. Frontiers expose safe parallelism but do not yet launch concurrent workers. It does not call external model APIs or render media, and it does not claim autonomous quality judgment. Later increments can add worker adapters, independent verifiers, concurrency, and selective recovery.
