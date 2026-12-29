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


## Cross-layer integration follow-up — 2026-12-28 (PR #306)

The follow-up test composes the existing AAPS reconciler with existing GENESIS/AAPS contracts; it does not add another reconciler or evidence store.

- `reconcile_sources()` produces `CONFLICTS_PRESERVED` / `CROSS_SOURCE_CONFLICT` for two distinct synthetic C12 source locators; the baseline remains unchanged and no winner is selected.
- Each candidate and the reconciliation bundle are persisted in the existing `runtime_v06.ArtifactRegistry`; the bundle records both candidate artifact IDs as parents. Reload verifies the stored hashes and parent lineage.
- The existing SINGULYAR adapter creates a review request bound to the exact conflict artifact. It remains `PENDING`, with no approval evidence, no transport consent and no release authority.
- Source locators and blob SHA values remain synthetic and unauthenticated. The registry's producer labels are provenance fields, not identity proof. The adapter's binding digest is not a signature.
- Exact code/test HEAD `9c70a16066e2877d180756b15b45b6bd2826856b`: `genesis-v05-watch` PR run `52271233808` and push run `52271240732` SUCCESS; `selftest` and `agent-pr-gate` run `52271240677` SUCCESS.
- The first attempt at HEAD `5fdf6ccef34e2f23aeda7a78a3716be574bc31e2` exposed a missing `tempfile` test import. The import was added before the successful exact-head runs above.

This remains a synthetic software integration result. No semantic adjudication, source authentication, human approval, production execution or release follows.
