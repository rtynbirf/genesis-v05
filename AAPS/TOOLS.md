# AAPS executable tooling

This directory contains small, standard-library-only tools for validating AAPS
evidence and machine-readable snapshots. These tools do not define new production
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

## Scope boundary

- No scheduler, agent runtime, generic evidence ledger, or quality engine is
  implemented here.
- The existing COMMONS taskgraph remains the reuse candidate for generic DAG
  mathematics; integration waits for source/API/license and compatibility
  verification.
- Existing GENESIS production gates remain owned by their current production
  implementation.
- A machine-readable authoritative cycle registry must wait for the original
  Master Cycle Registry and its complete field contract.
