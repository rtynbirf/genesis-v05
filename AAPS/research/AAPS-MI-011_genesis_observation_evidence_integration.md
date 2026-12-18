# AAPS-MI-011 — GENESIS Observation + Evidence Integration

**Date:** 2026-12-18  
**Status:** IMPLEMENTED / CLEAN-CHECKOUT CI PASSED  
**Scope:** One-way read-only integration of the GENESIS production manifest, AAPS observation adapter and evidence fingerprint audit.

## 1. Change delivered

AAPS previously ran three separate operations: normalize the GENESIS pipeline, check evidence file existence, and fingerprint referenced evidence. This wave composes the existing owners into one deterministic snapshot without introducing a second gate engine or evidence store.

New integration entry point:

`AAPS/integrations/genesis/build_aaps_snapshot.py`

Contract:

`AAPS/integrations/genesis/aaps-genesis-integration-snapshot.schema.json`

Regression tests:

`AAPS/integrations/genesis/test_build_aaps_snapshot.py`

CI:

`.github/workflows/aaps-genesis-integration.yml`

## 2. Data path

```text
GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json
                  |
                  +--> read_only_adapter.normalize_pipeline()
                  |       -> aaps.genesis-observation/0.1.0
                  |
                  +--> verify_manifest_evidence.audit()
                          -> manifest SHA-256
                          -> per-reference path / size / SHA-256
                          -> missing/empty list
                  |
                  v
       build_aaps_snapshot.build_snapshot()
                  |
                  v
       aaps.genesis-integration-snapshot/0.1.0
```

The composer checks that both subreports refer to the exact same manifest fingerprint and that evidence product IDs exist in the normalized observation. The summary is derived from source gate records; it does not rewrite or reinterpret their verdicts.

## 3. Ownership and safety invariants

- GENESIS remains owner of project artifacts, gate state and acceptance.
- AAPS is a read-only observer and evidence aggregator.
- PASS is not human signoff.
- Evidence paths are resolved inside the repository root; traversal is rejected by the evidence auditor.
- No task execution, rendering, release, approval or source mutation is performed.
- COMMONS taskgraph remains the generic graph solver; no cycle-to-task execution mapping is inferred.
- The reconstructed AAPS cycle graph remains non-executable and is not consumed by this integration.

## 4. Verification

Added tests cover:
- joined observation/evidence output;
- one shared manifest fingerprint;
- preservation of missing human signoff as null;
- gate-record and evidence-reference summary;
- rejection of manifests outside the repository root.

CI run triggered by the integration commits:
- [AAPS GENESIS read-only integration — run 50264793989](https://github.com/rtynbirf/genesis-v05/actions/runs/50264793989)
- Completed successfully on 2026-12-18; job `genesis-read-only-contract` passed all steps, including the unified snapshot build.

Implementation commits:
- snapshot composer: `dad19ee5e3420fa1cd19a96b42fc1c0724241e42`
- snapshot tests: `45e186eb75f24c64f479794297d7b9de2e284d5b`
- workflow integration: `87e861e6a307b70b26b2f727f4b60b8e39536411`
- JSON Schema: `122b6d6b7073455cb4820e8d0dd2aaa4fff19010`

## 5. Boundaries / open work

This snapshot is a transport-neutral observation envelope, not a production scheduler and not a universal quality verdict. It does not:
- establish semantic correctness of evidence;
- verify signatures, rights or license status;
- approve visual, motion, audio or narrative quality;
- authorize execution from reconstructed AAPS dependencies;
- write back to GENESIS or COMMONS.

Next engineering step after CI passes: publish the snapshot as a CI artifact with retention and digest, then define the separately versioned read-only COMMONS planning input only after artifact ownership and cycle contracts are reconciled.


## 6. Verified CI result — 2026-12-18

Run [50264793989](https://github.com/rtynbirf/genesis-v05/actions/runs/50264793989), commit `87e861e6a307b70b26b2f727f4b60b8e39536411`: **success**.

Observed from the real GENESIS manifest:
- Products: **3**
- Gate records: **24**
- Evidence references: **57**
- Unique present evidence files: **45**
- Missing or empty evidence references: **0**

Gate states were preserved, not reclassified:
- apo-chemu-001: 6 PASS, 1 BLOCKED, 1 NOT_STARTED
- apo-chemu-002: 5 PASS, 3 NOT_STARTED
- apo-chemu-003: 4 PASS, 4 NOT_STARTED

The unified snapshot command completed successfully after the adapter tests, normalization and evidence audit. No source mutation or human approval was performed.


## 7. CI artifact publication — 2026-12-18

The unified snapshot is now published as a run-scoped GitHub Actions artifact after all read-only checks pass.

- Workflow commit: `846c789564d4bdecb6ed504cb35e570498f63729`
- CI run: [50265428925](https://github.com/rtynbirf/genesis-v05/actions/runs/50265428925) — **success**
- Artifact: `aaps-genesis-snapshot-846c789564d4bdecb6ed504cb35e570498f63729`
- Artifact ID: `17211538755`
- Size: `7,653 bytes`
- GitHub artifact digest: `sha256:a1f25c99f9d41cef790c5866ed727445b1bab51e4954e2e7294d7cc07c8ac0b3`
- Retention: 30 days
- Upload action pinned to commit `65c4c4a1ddee5b72f698fdd19549f0f0fb45cf08`.

This makes the exact read-only integration result retrievable after CI. The artifact is not a release package, does not confer approval, and expires according to the configured retention policy.
