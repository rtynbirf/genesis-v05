# GENESIS META-ENGINE v0.1 — implementation contract

**Status:** EXPERIMENTAL / additive  
**Branch:** `feat/genesis-meta-engine-v0.1`  
**Scope:** structured-goal planning, typed DAG validation, callback execution, and hash evidence.

## What is implemented

`genesis_meta_engine.py` introduces a standard-library-only layer that is independent of the protected v0.5 implementation:

- `Operation`: explicit versioned input/output types and provided capabilities.
- `Goal`: required typed outputs and capabilities.
- `ProcessGenerator`: deterministic backward chaining from a goal into a topologically ordered plan; no caller-supplied DAG is required.
- `validate_plan`: rejects unknown operations, unsatisfied typed inputs, missing goals, duplicate producers, and dependency-order violations.
- `execute_plan`: invokes only supplied implementations; missing implementations return `BLOCKED`, while contract violations raise an error.
- `verify_evidence` and `accept`: verify operation contract fingerprints and output fingerprints before returning a verdict.

Run the regression suite:

```bash
python3 -m unittest -v test_genesis_meta_engine.py
```

The existing GENESIS v0.5 watch workflow also runs this suite. Its original 31 tests, lattice checks, operator-genesis run, and fail-closed witness assertions remain in place.

## Deliberate limits

This version does **not** claim to understand arbitrary natural-language tasks. The caller supplies a structured `Goal` and a registry of typed `Operation` contracts. It can generate a route that was not pre-authored as a DAG, but it cannot invent or implement missing executable code. Missing outputs or capabilities are reported explicitly; absent implementations block execution.

The planner currently uses deterministic first-match producer selection. It is an experimental route generator, not yet a globally optimal planner or a general resource scheduler.

Execution callbacks are supplied by the caller. The engine does not grant network, filesystem, credential, or external side-effect authority.

## Acceptance boundary

A green test suite proves only the tested behaviors in this module. It does not prove universal production, arbitrary task understanding, ecosystem-wide integration, or production readiness. No result is accepted merely because a plan was generated or an operation callback returned.

## Compatibility

This module does not modify `engine_v0_2.py`, `meta_operator.py`, `lattice.py`, or `witness_v05.py`. It uses no third-party dependencies and does not change Budget(24) or the existing append-only run ledger.
