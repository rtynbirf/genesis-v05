# COMMONS taskgraph adapter (read-only)

AAPS delegates generic dependency-graph mathematics to the existing
`rtynbirf/commons/taskgraph` package. This adapter does not copy the solver and
does not create a second scheduler.

## Pinned upstream

- Repository: `rtynbirf/commons`
- Commit: `7e2020a686d4e167aefd5b1be296558574d8091d`
- Package version: `0.51.0`
- License: Apache-2.0 (the adapter imports the upstream package; it does not vendor it)
- Core module Git blob SHAs are checked before import; see `adapter.py`.

The package modules used by this adapter are standard-library-only. The full
COMMONS project has other optional/runtime dependencies; AAPS loads only the
pinned `taskgraph` package from an explicit checkout path.

## Input contract

```json
{
  "schema": "aaps-dependency-graph",
  "version": "0.1.0",
  "name": "example",
  "nodes": [
    {"id": "story", "duration": 2},
    {"id": "storyboard", "duration": 3},
    {"id": "review", "duration": 1}
  ],
  "edges": [
    {"from": "story", "to": "storyboard"},
    {"from": "storyboard", "to": "review", "lag": 0.5}
  ]
}
```

Durations and lags are non-negative numbers. Duplicate nodes/edges, unknown
endpoints, self-edges, cycles, and non-finite values fail closed.

## Run

```bash
python AAPS/integrations/commons_taskgraph/adapter.py graph.json \
  --commons-root /path/to/commons
```

The output contains makespan, earliest/latest finish, slack, critical path and
criticality. It is an analysis only: no work is dispatched, no artifacts are
changed, and no release is authorized.

## AAPS boundary

The adapter does not construct a production graph from the partial reconstructed
Master Cycle Registry. That graph must wait for the original registry and
verified artifact contracts. The caller must provide an explicit graph payload.
