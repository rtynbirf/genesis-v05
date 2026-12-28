# PROTOHUMAN-002 — Conflict-preserving source reconciliation pilot

**Status:** BOUNDED SOFTWARE EXPERIMENT · SYNTHETIC FIXTURES ONLY  
**Owner:** existing AAPS source-candidate reconciler  
**Purpose:** test whether separately located corrections can be compared without erasing provenance or silently selecting a winner.

## Question

When two independently identified sources provide different values for the same field of one target, does the existing reconciliation mechanism preserve both observations, expose the disagreement, and abstain from promotion?

## Existing mechanism reused

- `AAPS/registry/source_candidate_reconciler.py` validates the existing candidate envelope and compares each candidate with the non-canonical reconstruction.
- New `reconcile_sources()` composes that function. It adds no new evidence ledger, canonical registry, source fetcher, ranking system, or production runtime.
- The CLI accepts one candidate for the existing behavior, or two or more candidates for multi-source comparison.

## Protocol

1. Keep one fixed non-canonical baseline.
2. Submit two candidate records with distinct repository/ref/path/blob-SHA locators and the same target cycle.
3. Give both records a value for the same field.
4. Compare source-to-baseline results and cross-source results independently.
5. Preserve every source locator and candidate value.
6. Do not rank, choose, collapse, promote, or mutate the baseline.

## Observed synthetic fixture

- Candidate A and candidate B use distinct source locators and distinct fixture blob identifiers.
- Both target the same cycle and field (`name`).
- Candidate A matches the fixture baseline; candidate B conflicts with it.
- Cross-source result is `CROSS_SOURCE_CONFLICT`; both observations and locators remain present.
- The output has `winner: null`, `source_precedence_applied: false`, `values_collapsed: false`, `automatic_promotion: false`.
- Agreement fixtures are reported separately as `CROSS_SOURCE_AGREEMENT`; agreement is not promoted to canonical truth.
- Inputs targeting different cycles or reusing the same provenance locator are rejected.

## Interpretation and limits

This proves only that the reconciliation code preserves disagreement in synthetic test data. It does **not** establish that the fixture locators correspond to fetched or independently authenticated external sources, that either value is true, or that a human has adjudicated the conflict. The existing importer still treats blob SHA as a supplied provenance claim; source retrieval and independent blob verification remain separate steps.

No conclusion about subjective experience, consciousness, personhood, or semantic understanding follows from this software test.

## Run

```bash
python AAPS/registry/source_candidate_reconciler.py \
  --registry AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json \
  --candidate candidate-a.json candidate-b.json \
  --output reconciliation.json
```

The existing one-candidate CLI form remains supported. Full registry tests are required on the exact PR head.
