# AAPS-MI-017 — Source Candidate Reconciliation Importer

**Date:** 2026-12-18  
**Status:** IMPLEMENTED; CI RUN PENDING  
**Scope:** Read-only, field-level comparison of a source-backed cycle candidate against the non-canonical MCR reconstruction.

## Implementation

- `AAPS/registry/source_candidate_reconciler.py` validates candidate provenance and compares supported cycle fields.
- `AAPS/registry/test_source_candidate_reconciler.py` covers matches, conflicts, new evidence, invalid SHA, unsupported fields, invalid baseline authority and missing source locators.
- Existing `.github/workflows/aaps-cycle-registry.yml` runs the complete registry unittest suite on changes under `AAPS/registry/**`.

## Candidate input contract

A candidate JSON object contains:
- `cycle_id`: cycle identifier such as `C12`;
- `source.repository`, `source.ref`, `source.path`: exact source locator;
- `source.blob_sha`: 40-character Git blob SHA;
- `fields`: one or more of name, version, status, responsibility, inputs, outputs.

Run:

```bash
python AAPS/registry/source_candidate_reconciler.py \
  --registry AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json \
  --candidate candidate.json \
  --output reconciliation.json
```

## Output semantics

Every candidate field is classified as `MATCH`, `CONFLICT` or `NEW_EVIDENCE`. The output records the source locator and counts. It explicitly sets automatic promotion, canonical authority, status mutation and baseline mutation to false.

## Safety boundary

- This importer does not fetch remote source files; the supplied locator and blob SHA are provenance claims to be independently verified against the named Git object.
- It does not modify either input.
- It does not infer that a candidate is canonical merely because its fields match.
- Human reconciliation remains mandatory before any registry update.
- This tool is not an executable production DAG or cycle execution authority.

## Next action

Feed exact source candidates discovered in non-default branches and historical commits through this importer, then independently verify each blob SHA before human adjudication.
