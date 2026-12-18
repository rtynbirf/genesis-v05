# AAPS-MI-011 — Clean-Checkout GENESIS Read-Only Integration Verification

**Date:** 2026-12-18  
**Status:** IMPLEMENTED; CI VERIFICATION PENDING  
**Scope:** Execute the committed GENESIS observation adapter and its contract tests against the actual repository pipeline manifest in GitHub Actions.

## Objective

Close the runtime-verification gap recorded by AAPS-MI-007. Source inspection and a locally reproduced harness are not equivalent to executing the exact committed adapter from a clean CI checkout.

## Changes

The AAPS validation workflow now performs, in order:
1. AAPS manifest validator regression tests.
2. Live AAPS graph/artifact/source-manifest validation.
3. The committed GENESIS adapter unit tests from `AAPS/integrations/genesis/`.
4. A real adapter invocation against `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`.
5. Assertions on the emitted observation: schema/version, read-only mode, no-source-mutation policy, three products and eight gates per product.

The smoke test writes only to the runner's temporary directory. It does not write to GENESIS or AAPS repository source files.

## Acceptance boundary

A passing run proves that the exact checked-out adapter can parse and normalize the actual manifest and preserve the declared read-only contract. It does not verify the referenced evidence files, establish human signoff, validate GENESIS release readiness, or authorize production execution.

## Verification

- Exact commit and workflow run: pending.
- Required result: all existing AAPS manifest tests, GENESIS adapter tests, live manifest validation and smoke-test assertions pass on the same commit.
- Any later commit requires a new run before this document can claim that later commit is verified.
