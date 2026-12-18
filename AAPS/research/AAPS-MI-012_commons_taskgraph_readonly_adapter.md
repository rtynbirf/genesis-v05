# AAPS-MI-012 — COMMONS TaskGraph Read-Only Adapter

**Status:** IMPLEMENTED; CI VERIFICATION PENDING  
**COMMONS pin:** `rtynbirf/commons@7e2020a686d4e167aefd5b1be296558574d8091d`  
**License checked:** Apache-2.0  
**Contract:** dependency-only; no schedule, ETA, run-history write, or execution authority.

## Implementation

`AAPS/integrations/commons/commons_taskgraph_adapter.py` imports the upstream `TaskGraph` and `kahn` API from the exact pinned checkout. It translates namespaced AAPS nodes and dependency edges into COMMONS TaskGraph, rejects malformed/ambiguous/duplicate endpoints and cycles, and emits a deterministic observation envelope with a topological order and SHA-256 of the canonical input JSON.

The adapter uses the neutral zero duration required by the upstream TaskGraph constructor only as an API placeholder. It does not call `makespan`, `early`, `late`, `criticality`, or any schedule function. Output explicitly marks durations unknown and critical path uncomputed. The topological order is a dependency validation result, not a production schedule.

## CI integration

CI checks out COMMONS at the full immutable commit above, runs six adapter contract tests, then runs the adapter against the current AAPS dependency graph. No upstream code is copied or modified; no COMMONS history or GENESIS source is written.

## Acceptance

- [x] Pin upstream full commit and verify Apache-2.0 license.
- [x] Use the upstream public TaskGraph API; do not fork the solver.
- [x] Preserve AAPS/GENESIS namespaces.
- [x] Reject duplicate edges, unknown endpoints, cycles, and authority escalation.
- [x] Preserve unknown durations; do not publish ETA/critical path.
- [ ] Clean-checkout CI pass on exact PR HEAD.
- [ ] Independent review and normal protected merge.

## Limits

This is a read-only dependency-graph integration, not an orchestration service and not proof that the partial reconstructed AAPS registry is complete. It does not map AAPS cycles onto GENESIS gates or alter any production gate.
