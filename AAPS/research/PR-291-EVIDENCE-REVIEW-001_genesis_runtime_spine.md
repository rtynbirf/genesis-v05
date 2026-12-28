# PR-291-EVIDENCE-REVIEW-001 — GENESIS unified runtime spine

**Review date:** 2026-12-28  
**Repository:** rtynbirf/genesis-v05  
**Target PR:** #291 — feat(runtime): unify derivation fencing, Intent dispatch and adaptive recovery  
**PR head inspected:** `0c503f5c7ab964cee62be5dcc14bd40dbd79473c`  
**PR base inspected:** `252373989ae9cdf4ca69592f14e48d91176ba9b5`  
**Disposition:** `PROMISING / NOT INDEPENDENTLY APPROVED / DO NOT MERGE SOLELY ON CI`

## 1. Executive finding

PR #291 is a materially relevant integration candidate for the GENESIS capability gaps. It is not merely a proposal: the PR head contains substantial changes to the existing distributed runtime and Intent runtime, adds a durable Intent envelope/dispatch module, and adds regression tests. The exact PR head has successful GitHub Actions checks.

This review does **not** establish production readiness, true exactly-once external effects, networked multi-host execution, independent trust-domain verification, or authorization to resume paused production.

## 2. Exact-head CI evidence

The following checks were observed on the exact PR head `0c503f5c7ab964cee62be5dcc14bd40dbd79473c`:

- `genesis-v05-watch`: completed SUCCESS — run 52268456886.
- `А ПОЧЕМУ? — agent PR gate`: completed SUCCESS — run 52268456994.
- Check runs: `genesis`, `agent-pr-gate`, and `selftest` all completed SUCCESS on the exact head SHA.

These checks establish that the configured test workflows passed for this PR revision. They do not establish independent review or production acceptance.

## 3. Scope observed in PR file list

The PR changes 19 files, including:

- `distributed_v09.py` (+1178 / -154)
- `intent_envelope_v01.py` (new, +888)
- `intent_runtime_v08.py` (+149 / -23)
- `real_video_runtime_v08.py` (+92 / -4)
- `test_distributed_v09.py` (+675 / -17)
- `test_intent_envelope_v01.py` (new, +566)
- `test_intent_runtime_v08.py` (+237 / -1)
- `test_real_video_runtime_v08.py` (+176 / -3)
- workflow, README, TODO, KNOWN_ISSUES, WORK_REPORT, AGENTS, CODEOWNERS, and accountability-law documentation.

This is a broad integration change, not a narrow adapter patch. Runtime changes and governance/documentation changes are bundled in one PR. Reviewers should explicitly decide whether that coupling is intended or whether governance edits should be separated.

## 4. Positive evidence in the PR description

The PR describes these safeguards:

- durable Intent idempotency and cross-process journal locking;
- fail-closed crash recovery;
- monotonic claim-generation fencing;
- immutable derivation identity and parent revision binding;
- targeted descendant invalidation;
- replacement only for finally FAILED tasks;
- replacement must cover all outputs and use a new process ID;
- inherited acceptance rules cannot be weakened;
- superseded tasks cannot be claimed again;
- bounded adaptive replanning;
- media master verification remains distinct from packaging;
- no exactly-once guarantee is claimed for external side effects.

These are claims in the PR description and require code-level review and adversarial tests before acceptance.

## 5. Boundaries and unresolved questions

1. **No independent review observed.** The PR review endpoint returned an empty review list at the time inspected. Passing selftest/agent gate is not a substitute for an independent reviewer.
2. **No external side-effect exactly-once guarantee.** The PR explicitly disclaims this. Any worker performing external actions still needs idempotency keys, reconciliation, or compensating-action semantics at the provider boundary.
3. **Shared-store vs networked multi-host.** The existing distributed runtime's documented scope is shared-filesystem coordination. Do not mark networked multi-host execution complete without a separate lease authority and two-host crash/fencing tests.
4. **Trust-domain independence.** A passing Witness workflow does not alone prove independent implementation or identity of the reviewer. Inspect imports, canonicalization, artifact binding, and reviewer identity separately.
5. **Production remains paused.** The PR description says production pause, G0–G7, approvals and release authorization are unchanged. No merge or CI result should be interpreted as permission to resume production.
6. **Capability registry is anchored to a historical baseline.** The current `CAPABILITY_REGISTRY_v01.json` on main identifies baseline commit `fe762cf46997aebbf3159fa151ecf397fe8f9ad8` and run `52272329881`. That registry is an evidence snapshot, not a live inventory of PR #291. Do not silently rewrite the baseline or treat PR checks as evidence for the old baseline.

## 6. Capability impact — provisional

| Capability | Potential effect of PR #291 | What remains to prove |
|---|---|---|
| distributed_runtime | Strengthens shared-store runtime and lifecycle integration | exact current-head recovery/fencing evidence; no duplicate external effects |
| intent_to_artifact | Retains existing artifact authority while adding dispatch/recovery | end-to-end integration on exact head and failure-path acceptance |
| independent_witness | Adds cross-version independent VERIFY integration | genuinely separate trust domain, canonicalization and identity |
| real_video_master_verify | Hardens master measurement/verification path | independent editorial/aesthetic QA and explicit production authorization |
| networked_multi_host | No completion claim supported | networked lease authority and two-host failure tests |
| aaps_orchestrator | No direct completion claim supported | bounded AAPS worker dispatch integration, preserving authority boundaries |

This table is a review hypothesis, not a registry status update.

## 7. Recommended decision sequence

1. Keep PR #291 open; do not merge on green CI alone.
2. Obtain a reviewer who did not author the branch and have them inspect the runtime diff and tests.
3. Review the high-risk invariants directly: lease expiry, generation fencing, stale worker completion, crash windows, replacement acceptance inheritance, invalidation ancestry, and journal recovery.
4. Run adversarial tests for replay, tampering, duplicate external effects, process kill at each persistence boundary, clock skew, concurrent claims, and corrupted/missing artifacts.
5. Decide explicitly whether governance/accountability edits belong in this runtime PR.
6. After review, update capability evidence against a new exact merged baseline; do not backdate the existing registry snapshot.
7. Keep production pause and human release gates unchanged until the relevant production-specific acceptance process passes.

## 8. Relationship to SINGULAR EMERGENT

This review demonstrates a useful SINGULAR EMERGENT discipline: distinguish source facts, CI evidence, PR-author claims, review hypotheses, and unresolved questions. It is **not** a comparative validation of SINGULAR EMERGENT and does not demonstrate that the methodology outperforms a simpler baseline.

**Final disposition:** PR #291 is the strongest currently identified integration candidate for the distributed-runtime/Intent spine. Its exact-head CI is green. It remains unmerged and lacks observed independent review; production readiness and networked multi-host capability remain unproven.
