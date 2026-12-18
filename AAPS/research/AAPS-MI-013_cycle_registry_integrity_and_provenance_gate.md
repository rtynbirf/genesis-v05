# AAPS-MI-013 — Cycle Registry Integrity & Provenance Gate

**Date:** 2026-12-18  
**Status:** IMPLEMENTED / CI VERIFIED  
**Scope:** Integrity and safety of the existing non-canonical MCR reconstruction; not canonical registry discovery.

## Result

Added a standard-library validator for `AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json` and wired it into a dedicated GitHub Actions workflow.

The validator checks:
- reconstruction authority remains `non_canonical_reconstruction`;
- `canonical_registry_found=false` and `execution_authority=false`;
- the source Markdown exists inside the repository and its Git blob SHA-1 matches the recorded source fingerprint;
- cycle IDs are correctly formed and unique;
- statuses belong to the explicit reconstruction vocabulary;
- implementation status remains `UNKNOWN` absent implementation evidence;
- every dependency endpoint references a registered cycle;
- self-dependencies are rejected;
- reconstructed edges remain `HISTORICAL_RECONSTRUCTION` and `executable=false`;
- non-inferences and reconciliation requirements remain present.

## Files

- `AAPS/registry/validate_cycle_registry.py` — validator.
- `AAPS/registry/test_validate_cycle_registry.py` — six regression tests.
- `AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json` — validated input.
- `.github/workflows/aaps-cycle-registry.yml` — dedicated CI gate.

## Verification

- Workflow: [AAPS reconstructed cycle registry validation](https://github.com/rtynbirf/genesis-v05/actions/runs/50267265934)
- Run ID: `50267265934`
- Result: **SUCCESS**
- Validator step: success.
- Regression test step: success.
- Workflow commit: `c74def3384eced0621a28a9642796a88b49bf322`.

## Boundary

This gate verifies internal integrity and provenance of the reconstruction. It does **not** prove that the original Master Cycle Registry has been found, validate the correctness of reconstructed architectural decisions, or authorize cycle execution. Canonical discovery and original-specification reconciliation remain open.

## Next engineering action

Build a source-candidate reconciliation importer that records candidate repository/ref/path/blob SHA and produces a field-level diff against this reconstruction. It must not overwrite reconstructed values or promote statuses automatically.
