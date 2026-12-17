# AAPS-MI-006 — Read-only Integration Pilots: GENESIS × COMMONS

**Date:** 2026-12-17  
**Status:** IMPLEMENTATION PILOT / READ-ONLY / HUMAN REVIEW PENDING  
**Workspace:** `rtynbirf/genesis-v05/AAPS/`  
**Scope:** first executable adapters from the AAPS control plane to the existing GENESIS project data plane and COMMONS graph solver. This wave does not claim that all sibling repositories are audited or that production execution is integrated.

## 1. Result

The first two integration seams now have executable, fail-closed prototypes:

1. **GENESIS project adapter** reads the existing `PRODUCTION_PIPELINE.json`, exposes G0–G7 states and human sign-off separately, and reports evidence-file existence, size and SHA-256. It never writes to the project.
2. **COMMONS taskgraph adapter** imports the existing graph solver from a pinned COMMONS checkout, verifies the source commit and module blob hashes, and computes DAG timing/criticality for an explicitly supplied graph. It never dispatches work.

The partial Master Cycle Registry reconstruction is also represented as machine-readable JSON and validated without promoting UNKNOWN, reported or proposed entries.

## 2. GENESIS adapter

**Owner remains:** `rtynbirf/genesis-v05/GENESIS/production/apo-chemu/`

- Source: `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`
- Source blob SHA: `6dde1ad9ed1020e8a4b739859092e610586bef7a`
- Source schema: `genesis-production-pipeline`, version `1.5`
- Adapter: `integrations/genesis_project/adapter.py`
- Tests: `tests/test_genesis_project_adapter.py`

Read model:
- each product and G0–G7 gate;
- original gate status, date, owner and note;
- human sign-off value and a separate recorded/not-recorded/invalid state;
- each evidence path with PRESENT / MISSING / EMPTY / UNSAFE_PATH / INVALID / UNAVAILABLE;
- byte length and SHA-256 for present evidence.

Safety:
- source blob drift fails closed;
- absolute paths and paths resolving outside the repository root are rejected;
- missing gate is UNKNOWN; malformed gate is INVALID;
- PASS is not converted into human acceptance;
- the adapter does not infer overall release readiness;
- no GENESIS files, statuses, assets or production jobs are modified.

## 3. COMMONS taskgraph adapter

**Owner remains:** `rtynbirf/commons/taskgraph/`

- Upstream commit: `1f1bf083d3126c17042ca7fa77059adca5f476bc`
- Package version: `0.51.0`
- License: Apache-2.0
- Adapter: `integrations/commons_taskgraph/adapter.py`
- Tests: `tests/test_commons_taskgraph_adapter.py`

Before import, the adapter verifies:
- detached/checked-out Git HEAD equals the pinned commit;
- Git blob hashes for `taskgraph/__init__.py`, `graph.py`, `sweep.py`, `schedule.py` and `semiring.py`;
- imported module paths resolve to the pinned checkout;
- package version is exactly `0.51.0`.

Input is a versioned AAPS graph payload with explicit nodes, durations, probabilities, dependency edges and non-negative lags. The adapter rejects duplicate IDs/edges, invalid endpoints, non-finite or negative durations, invalid probabilities, self-edges and cycles. Output includes makespan, earliest/latest finish, slack, critical path and criticality.

This is graph analysis only. It does not schedule workers, execute tasks, mutate COMMONS, or authorize release. The graph is caller-supplied; the adapter does not invent dependencies from the partial registry reconstruction.

## 4. Registry reconstruction tooling

- Machine-readable file: `registry/reconstruction.snapshot.json`
- Source: `registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md`
- Source blob SHA: `8542eab247b2503a0b8251b771e0295f65503361`
- Validator: `tools/validate_registry.py`

The snapshot is explicitly `canonical: false`, `status: PARTIAL`. It preserves all ten reconstructed entries and keeps UNKNOWN, reported acceptance, reported registration and proposal evidence distinct. The validator rejects duplicate IDs, missing provenance and unsupported status promotion.

## 5. CI and verification

The isolated AAPS workflow fetches COMMONS at the exact pinned commit into a temporary CI checkout, then runs:
- reconstructed registry validation;
- all AAPS unit tests, including integration tests against the actual pinned COMMONS package;
- Python compilation for AAPS tools, adapters and tests.

**CI status:** pending final run on the PR head SHA. Do not treat this document's implementation status as production acceptance.

## 6. Boundaries not crossed

- No authoritative Master Cycle Registry has been recovered.
- No canonical production dependency graph has been generated.
- No GENESIS gate, asset or release status has been changed.
- No COMMONS source has been copied or modified.
- No external orchestration runner, agent runtime, renderer or DCC has been connected.
- No new production cycle or architecture law is approved by this pilot.

## 7. Next work

1. Reconcile the original Master Cycle Registry and full specifications for C12/C13/C14/C16/C17/I74/I75/F28.
2. Extract verified artifact types, producer/consumer ownership and contract versions from GENESIS and the accepted cycle specifications.
3. Build the first AAPS dependency graph only from those verified contracts; keep unknown edges explicit.
4. Compare graph-analysis output with a manually reviewed expected plan.
5. Benchmark POLYMATH OS execution boundary against existing multi-agent candidates; keep execution separate from graph planning.
6. Continue source/manifest audit of the remaining 69 repositories and record license, tests, runtime and owner evidence before further adapters.

**Conclusion:** AAPS now has two concrete read-only integration seams and a provenance-safe registry snapshot. The federation is not yet a production control plane: canonical registry reconciliation, owner review and runtime acceptance remain open.
