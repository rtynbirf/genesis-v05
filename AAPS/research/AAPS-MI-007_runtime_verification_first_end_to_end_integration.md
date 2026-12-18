# AAPS-MI-007 — Runtime Verification & First End-to-End Integration

**Date:** 2026-12-17  
**Status:** COMMONS CLEAN-CHECKOUT RUNTIME CONTRACT PASSED; GENESIS CLEAN-CHECKOUT RUNTIME AND EVIDENCE-FILE AUDIT STILL OPEN  
**Canonical workspace:** `AAPS/`

## 1. Verification performed

### GENESIS source manifest

Read the current `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json` from the default branch. GitHub blob SHA: `6dde1ad9ed1020e8a4b739859092e610586bef7a`.

A structural contract check against the actual manifest found:
- schema: `genesis-production-pipeline`;
- source version: `1.5`;
- 3 products;
- exactly 8 gates (G0–G7) for each product;
- 24 gate records total;
- status counts: 15 PASS, 1 BLOCKED, 8 NOT_STARTED;
- no missing G0–G7 records;
- no status outside the validator's declared vocabulary.

This is a manifest-structure check, not a run of GENESIS's filesystem validator. Evidence file existence and content were not independently checked by this operation.

### Adapter unit tests

The four committed baseline test cases were reproduced in an isolated local Python harness and passed (4/4):
- valid normalization with null signoff preserved;
- unknown status rejected;
- missing gate rejected;
- non-string evidence rejected.

Important limitation: the isolated harness used a local reproduction of the committed adapter/test logic, not a clean clone executing the exact repository checkout. After this baseline run, the adapter and tests were amended to preserve top-level GENESIS source metadata; those latest amended files have not yet been executed. Therefore the committed test suite is **not yet declared runtime-verified**.

### Metadata preservation correction

Source inspection exposed a lossy mapping: GENESIS has top-level `tz`, `roadmap`, `gates_doc`, `validator` and `rules` fields which the first adapter version did not carry forward. MI-007 corrects this by preserving them under `source.source_artifacts`. Contract tests were extended for this behavior. The update is committed but awaits clean-checkout execution.

## 2. COMMONS taskgraph pin

Pinned the inspected COMMONS repository default-branch head to full commit:

`rtynbirf/commons@7e2020a686d4e167aefd5b1be296558574d8091d`

Inspected at this exact commit:
- `specs/SPEC-0011-taskgraph.md`;
- `taskgraph/graph.py`;
- `taskgraph/schedule.py`.

Confirmed API facts:
- `TaskGraph.add(v, dur=0.0, prob=1.0)` adds a task;
- `TaskGraph.dep(u, v, w=0.0, cost=0.0, cap=None)` adds a directed dependency;
- graph exposes `dur`, `prob`, `adj`, `cost`, `cap`, `preds`, `succs`, `edges`, `sources`, `sinks`;
- `makespan(g)` returns makespan, early values, late values, slack and a critical path;
- the graph object rejects duplicate vertices, missing endpoints, self-loops, negative durations and invalid probabilities;
- SPEC-0011 describes a pure planning library; it does not own execution history or production approval.

The commit is pinned for reproducibility. No COMMONS code was copied or modified.

## 3. Integration model established

The first graph should model only dependencies that are actually documented. GENESIS gate order is not automatically equivalent to every AAPS cycle dependency. In particular:
- GENESIS G0–G7 remain project gate IDs;
- AAPS cycle IDs remain a separate namespace;
- no duration is fabricated for a gate or cycle;
- a dependency edge means prerequisite ordering, not authorization;
- unknown duration is not converted into zero-duration work for a schedule claim.

The next adapter should therefore initially produce a dependency-only graph or require explicitly supplied duration metadata. It must not publish a critical-path ETA until durations have provenance and units.

## 4. Current end-to-end status

| Stage | Result | Evidence |
|---|---|---|
| Read current GENESIS manifest | PASS | Source blob SHA and 3×8 gate structural check |
| Validate status vocabulary and gate coverage | PASS | 24 records, no invalid/missing gates |
| Normalize through committed adapter | PARTIAL | Baseline logic harness passed; latest metadata amendment not run |
| Verify evidence files on disk | NOT RUN | Requires clean checkout and GENESIS validator |
| Pin COMMONS graph implementation | PASS | Full commit SHA recorded |
| Execute COMMONS TaskGraph against AAPS-derived graph | NOT RUN | Requires cloned package/runtime and contract tests |
| Production mutation/render/release | PROHIBITED | No execution adapter or approval contract in this wave |

## 5. Next exact verification commands

From a clean checkout, run:

```bash
cd AAPS/integrations/genesis
python3 -m unittest -v
python3 read_only_adapter.py ../../../GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json --source-ref <genesis-commit-sha> --output /tmp/aaps-genesis-observation.json
```

Then run the GENESIS validator from the repository root as a separate production-source audit. Its expected non-zero exit can represent an in-progress production state; inspect its report rather than treating every non-zero exit as a broken adapter.

For COMMONS, check out the pinned commit, run its own taskgraph tests, and create a small AAPS-owned adapter contract test using a fixture with explicit dependency edges and explicit duration units. Verify deterministic output and cycle rejection. Do not write to COMMONS run history.

## 6. Decision and boundary

MI-007 does not declare the adapter production-ready and does not change any GENESIS gate. It establishes a verified source-manifest shape, pins the graph donor, records the mapping correction and identifies the remaining runtime proof.

**Next gate:** clean-checkout verification of the amended GENESIS adapter, followed by a minimal COMMONS graph contract test. Only after both pass should AAPS claim its first verified read-only cross-system data path.


## 7. COMMONS clean-checkout runtime verification (2026-12-18)

GitHub Actions workflow: [AAPS COMMONS integration](https://github.com/rtynbirf/genesis-v05/actions/runs/50244597409)

- Run: `50244597409`
- Commit: `b2d1a889eceddeb1572538d49591e404c21a976f`
- Job `commons-runtime-contract`: **success**
- Pinned COMMONS package installation: **success**
- AAPS adapter contract test against the real upstream `taskgraph` implementation: **success**

This closes the COMMONS runtime contract item only. It does not execute production tasks, authorize reconstructed AAPS edges, verify GENESIS evidence files, or establish a production scheduler.

Updated stage table:
| Stage | Result | Evidence |
|---|---|---|
| Read current GENESIS manifest | PASS | Source blob SHA and 3×8 gate structural check |
| Validate status vocabulary and gate coverage | PASS | 24 records, no invalid/missing gates |
| GENESIS adapter clean-checkout runtime | NOT VERIFIED | No corresponding clean-checkout run recorded here |
| Verify GENESIS evidence files on disk | NOT RUN | Separate GENESIS validator/audit required |
| Pin COMMONS graph implementation | PASS | Full commit SHA recorded |
| COMMONS adapter against pinned upstream runtime | PASS | Actions run 50244597409, job commons-runtime-contract |
| Production mutation/render/release | PROHIBITED | No execution adapter or approval contract |


## 8. Adapter hardening follow-up (2026-12-18)

After the successful run above, numeric validation was hardened to reject integers too large for finite floating-point conversion, and regression tests were added for overflow and negative dependency capacity.

- Adapter hardening commit: `d3b30bdc7bf3bd5c6a731709f9ab79fd3834989c`
- Regression test commit: `4d3d439f92100db31f6db9698f08646da5779c0f`
- Follow-up CI run: [50245952388](https://github.com/rtynbirf/genesis-v05/actions/runs/50245952388)
- At documentation time the follow-up run was still in progress. The previous revision passed run 50244597409; the hardened revision must not be called passed until run 50245952388 completes successfully.


## 9. Hash-producing evidence audit — 2026-12-18

The evidence verifier now emits a machine-readable inventory containing the source manifest SHA-256, every product/gate/reference tuple, repository-relative path, byte size and SHA-256 for each present evidence file. It rejects manifest paths outside the checkout and evidence references that escape the repository root.

- Implementation: `AAPS/integrations/genesis/verify_manifest_evidence.py`
- Regression tests: `AAPS/integrations/genesis/test_verify_manifest_evidence.py`
- Implementation commit: `6ecccb50d1be49f6c0d5c830f3b2347efb5bf2b1`
- Test commit: `d227303a4d0b34a1aa7230aa7d53c9adda168b88`
- Clean-checkout CI: [run 50252024662](https://github.com/rtynbirf/genesis-v05/actions/runs/50252024662) — **success**
- Job `genesis-read-only-contract`: **success**
- GENESIS adapter tests: **success**
- Actual production manifest normalization: **success**
- Evidence references: **57**
- Unique present files: **45**
- Missing or empty references: **0**

The audit fingerprints referenced files but does not validate their semantic correctness, signatures, licensing, or human approval. Duplicate references across gates remain separate provenance records. The workflow report is emitted in CI logs and is not a production release attestation.
