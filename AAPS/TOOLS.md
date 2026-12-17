# AAPS executable tooling

This directory contains small, standard-library-only tools for validating AAPS
evidence and reading existing production state. They do not define new production
cycles, change artistic canon, or authorize production execution.

## Registry reconstruction validator

The initial machine-readable file is deliberately named
`registry/reconstruction.snapshot.json`. It is a partial, provenance-labelled
reconstruction of the missing Master Cycle Registry—not a replacement or a
canonical registry.

Run from the repository root:

```bash
python AAPS/tools/validate_registry.py
python -m unittest discover -s AAPS/tests -p 'test_*.py'
```

The validator rejects duplicate IDs, missing provenance, implicit blanks,
uncontrolled status values, and promotion of proposed/reported entries to
accepted status. It preserves `UNKNOWN` rather than guessing.

## GENESIS project adapter

`integrations/genesis_project/adapter.py` reads the pinned GENESIS project
pipeline and emits a normalized JSON snapshot. It validates the upstream Git
blob SHA, reports gate status and human sign-off separately, and checks whether
evidence files exist, are non-empty, and remain inside the repository root.

It is read-only. It does not change gate states, write to the project, approve
assets, or dispatch production work. See
`integrations/genesis_project/README.md` for the pinned source contract.

## COMMONS taskgraph adapter

`integrations/commons_taskgraph/adapter.py` imports the existing COMMONS
`taskgraph` package at a pinned commit and verifies the Git blob SHA of each
module before use. The adapter computes DAG timing, slack, critical path and
criticality from an explicitly supplied graph; it does not dispatch work.

The AAPS CI fetches the exact upstream commit into a temporary checkout and runs
integration tests against that real package. No upstream source is copied into
this repository.

## Scope boundary

- No scheduler, agent runtime, generic evidence ledger, or quality engine is
  implemented here.
- The existing COMMONS taskgraph remains the reuse candidate for generic DAG
  mathematics; runtime integration waits for owner/contract approval and a
  version-pinned compatibility check.
- Existing GENESIS production gates remain owned by their current production
  implementation.
- A machine-readable authoritative cycle registry must wait for the original
  Master Cycle Registry and its complete field contract.
