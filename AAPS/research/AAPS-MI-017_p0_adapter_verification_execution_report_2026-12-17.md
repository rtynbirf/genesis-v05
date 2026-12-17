# AAPS-MI-017 — P0 Adapter Verification Execution Report

**Date:** 2026-12-17  
**Status:** PARTIAL CI PASS; GENESIS TEST DISCOVERY GAP CORRECTED; FINAL WORKFLOW RUN PENDING  
**PR:** #45 (draft)  
**Successful run HEAD:** `7270b26bf9c9d1a25ff8b4c93709fa4954663eb2`

## 1. Purpose

Execute the P0 verification sequence from MI-016: verify the existing GENESIS read-only adapter, registry validator/tests, and COMMONS TaskGraph adapter against the pinned upstream source. Record actual verification separately from source inspection.

## 2. Source snapshot inspected

At successful run HEAD `7270b26bf9c9d1a25ff8b4c93709fa4954663eb2`:
- GENESIS adapter: `AAPS/integrations/genesis/read_only_adapter.py`, blob `e3bcc5ca5d0d88b1f4651b89aeac8e864431d34b`.
- GENESIS adapter tests: `AAPS/integrations/genesis/test_read_only_adapter.py`, blob `0fa9487c2a302e16d171cc28e2b620dc795ab8f3`.
- COMMONS adapter: `AAPS/integrations/commons_taskgraph/adapter.py`, blob `c5249d76914199f8d2ce73134a90f100376a613c`.
- COMMONS adapter tests: `AAPS/tests/test_commons_taskgraph_adapter.py`, blob `cf4dd102a798fde4fa3082a12f8bc1dd37b06142`.
- Registry tests: `AAPS/tests/test_validate_registry.py`, blob `aa0a9a6a83711ba346c6367a520ae6a59401b043`.
- Workflow before correction: `.github/workflows/aaps-registry.yml`, blob `d0683b4f1b583abf203662e624a787834c5b183c`.

## 3. Successful CI run

GitHub Actions run:
- Run ID: `50152328356`
- Workflow: `AAPS Registry Tooling`
- Event: `pull_request`
- HEAD: `7270b26bf9c9d1a25ff8b4c93709fa4954663eb2`
- State/conclusion: `completed / success`
- Job: `registry-tooling`, completed successfully.

Verified completed steps:
1. Checkout — success.
2. Python 3.12 setup — success.
3. Fetch pinned COMMONS source at commit `7e2020a686d4e167aefd5b1be296558574d8091d` — success.
4. Validate reconstructed registry — success.
5. Run AAPS unit tests — success.
6. Compile AAPS tooling and adapters — success.

The workflow sets `AAPS_COMMONS_ROOT=/tmp/aaps-commons` for the AAPS tests, so the two COMMONS integration tests are configured to execute against the pinned checkout rather than skip for missing configuration.

## 4. Test-discovery gap found and corrected

The successful workflow's AAPS test command discovers `AAPS/tests/test_*.py`, which includes:
- `test_commons_taskgraph_adapter.py`;
- `test_validate_registry.py`.

However, the GENESIS adapter tests live outside that discovery root at `AAPS/integrations/genesis/test_read_only_adapter.py`. They were compiled but not executed by the successful run.

This is a CI coverage gap, not an adapter failure. Corrected `.github/workflows/aaps-registry.yml` by adding a separate test-discovery step:

```bash
python -m unittest discover -s AAPS/integrations/genesis -p 'test_*.py' -v
```

The workflow change is committed on the working branch (commit `63492df2fc4f56c793f470f86edf1737e5edae87`). A new CI run against the updated workflow is required before claiming complete P0 verification.

## 5. Earlier blocked run and local limitation

An earlier run `50151889527` for the preceding HEAD concluded `action_required` and had zero jobs. It was not a test failure or pass. The subsequent run `50152328356` was approved and completed successfully.

A separate local clean clone attempt could not resolve `github.com` from this execution environment. The successful verification therefore comes from GitHub Actions' clean runner, not from a local checkout in this session.

## 6. Source-level review

- GENESIS adapter preserves source metadata and G0–G7 status/signoff independently; evidence paths remain references, not verified files.
- COMMONS adapter checks the full pinned commit and five module blob hashes before importing upstream code; it rejects malformed graph nodes/edges and cycles, and declares execution unauthorized.
- COMMONS tests cover graph validation and conditionally execute upstream analysis when `AAPS_COMMONS_ROOT` is set.
- Registry tests cover non-canonical status, duplicate IDs, explicit UNKNOWN values, provenance and prohibited promotion.

These source observations supplement but do not replace runtime results.

## 7. Remaining acceptance criteria

- [x] Clean GitHub runner checked out source.
- [x] Pinned COMMONS source fetched successfully.
- [x] Registry validator passed.
- [x] AAPS tests passed on successful run.
- [x] AAPS tools/adapters compiled.
- [x] COMMONS integration tests were configured to use pinned checkout.
- [x] GENESIS adapter test-discovery omission identified.
- [x] Workflow corrected to execute GENESIS adapter tests separately.
- [ ] New CI run on the corrected workflow succeeds.
- [ ] Confirm GENESIS adapter test count and output in that run.

## 8. Integration decision

Keep P0 open until the corrected workflow run completes successfully. No adapter logic was changed because no runtime defect has been established. No live communicator, production mutation, scheduling, signoff or release action is enabled.

**Decision:** retain the existing donor-owned adapters; improve verification coverage; do not create a replacement subsystem.
