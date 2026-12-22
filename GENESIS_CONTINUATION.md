# GENESIS continuation checkpoint

**Date:** 2026-12-22  
**Purpose:** durable handoff for any agent continuing INIT-GEN-001 in this repository.  
**Canonical architecture:** [GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md](GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md)  
**Account initiative:** INIT-GEN-001 in [rtynbirf/INITIATIVES.md](https://github.com/rtynbirf/rtynbirf/blob/main/INITIATIVES.md)

## Mission

ONE INTENT → ONE VERIFIED MECHANISM. GENESIS must not only produce a result; it must discover missing capabilities, derive them from existing verified foundations, execute and independently test them, prove them, admit them into reusable capability space, and demonstrate safe capability growth.

This continuation plan extends the existing architecture target. It does not create a second runtime, registry, manifest, event journal, Witness, Judge, or production workflow. The 1,585-operation catalog is knowledge to be selected from, not a mandatory execution order. External practices are orientation and evidence sources, not governing templates.

## Repository snapshot observed

- Repository: rtynbirf/genesis-v05
- main SHA: fa064e74d168beecfed1614256a07dd1f926143d
- Current work branch: docs/genesis-capability-evolution-roadmap-v1
- This branch is documentation-only; main has not been changed.
- Root AGENTS.md rules apply: do not touch engine_v0_2.py; do not weaken witness_v05.py or genesis-v05-watch fail-closed assertions; preserve append-only history; do not increase Budget(24) without explicit authorization; keep executable core stdlib-only; report numbers only from runs.
- “А ПОЧЕМУ?” remains a separate domain workload with explicit human gates. This engineering continuation does not authorize production launch or changes to episode content/assets.

## Existing mechanisms — reuse before invention

- planner_v06.py: process ontology and DAG planning.
- runtime_v06.py: execution, task state, artifacts, replay/recovery.
- genesis_pipeline_v07.py: one-run orchestration, Run Manifest, Final Artifact Gate.
- intent_runtime_v08.py: one-call Intent boundary.
- distributed_v09.py: durable/distributed task execution.
- creative_discovery_v10.py: bounded hypothesis discovery; incomplete search must remain explicit.
- meta_operator.py: operator composition and capability experiments.
- witness_v05.py: existing witness; do not call it independent if trust/process is shared.
- real_video_runtime_v08.py / media adapters: real media-worker boundary and structural QA.
- Asset Contract / Intent-to-Film, Living Film State, input snapshot, derivation lineage, Judge, and signed CI attestation appear in open PRs listed below; presence on a PR branch is not presence on main.

## Open PR snapshot (GitHub API observed 2026-12-22)

| PR | State | Head | Base | Continuation note |
|---|---|---|---|---|
| #268 | OPEN | f6285fe5 | main | Adaptive recovery and fail-closed measured QA; exact-head CI must be refreshed. |
| #269 | OPEN | db4e21a1 | agent/wp01-full-production | 192 commits / 62 files; stacked branch, not directly based on main. Do not merge blindly. |
| #270 | OPEN · DRAFT | 525a2dd9 | main | Living Film State projection; verify current checks/review before integration. |
| #272 | OPEN | 0dbc81fa | main | Discovery search-budget integrity; refresh exact-head CI. |
| #275 | OPEN | d179cc71 | main | Input snapshot; review requires derivation identity and claim fencing. |
| #277 | OPEN · DRAFT | 86623098 | main | Derivation lineage; review requires selected derivation pointer, #275 integration, invalidation, canonical execution descriptor. |
| #279 | OPEN · DRAFT | 147f1e62 | main | Judge module runs inside Producer process; no isolated trust domain yet. |
| #280 | OPEN · DRAFT | 72351733 | main | OIDC/Sigstore attests CI_EXECUTION_OBSERVED only, not product correctness or candidate release. |

PR #278 lookup returned HTTP 404 in this inspection; #277 references it for derivation-aware invalidation. Search Issues and PRs before concluding no tracker exists. Some API payloads included merge_commit_sha while state=open and merged=false; never infer merge from that field. Refresh merged/merged_at, branch refs, exact checks, and review threads before action.

## Roadmap — dependency-aware, not a fixed conveyor

### M0 — Live integration inventory (FIRST)
Refresh main and all relevant PRs, their exact head/base SHAs, changed files, review threads, dependencies and check runs. Build a component → code → tests → PR → evidence → gap matrix. Distinguish main / PR-only / local-test / exact-head CI / independently verified / signed / merged. Do not change production assets.

### M1 — Identity and lineage integrity (critical engineering slice)
Resolve #275 + #277 interaction in one current-main-based, focused PR:
- exact input identity is (artifact_id, derivation_id), not content ID alone;
- authoritative selected/current derivation pointer per logical artifact;
- monotonically increasing claim-generation fencing token;
- atomic publication requires exact generation and exact parent revisions;
- derivation-aware downstream invalidation;
- canonical execution descriptor includes worker/config/tool/model/provider versions and relevant environment.
Reuse the existing SQLite store and manifests. Add combined stale-input, same-content re-derivation, stale-worker and recovery tests.

### M2 — Capability graph and gap detection
Build a typed logical graph over existing Planner, MetaOperator, process definitions, worker interfaces, artifacts and evidence. It is not a second registry. Prove FOUND / REUSE / ADAPT / COMPOSE / GAP / UNKNOWN / BLOCKED decisions, compatibility and search coverage.

### M3 — Capability derivation
Compose first, adapt second, generate new code only when necessary. Candidate must cite source capability versions, contracts, evidence and transformation rationale. Execute in a bounded sandbox with least privilege; failed candidates remain recorded and are not admitted.

### M4 — Candidate freeze and reproducibility
Define one immutable Candidate Package binding source revision, dependencies, worker configuration, exact inputs and derivations, outputs, tests, manifest and evidence. Canonical digest; reject tampering, path traversal, duplicate paths and dependency drift. Extend existing artifact/manifest mechanisms.

### M5 — Isolated verification
Move verification from a separate module in the Producer process to a separate trust domain. Verifier code is pinned to a trusted revision. Candidate is hostile input; never run it with signing secrets. Add positive, negative, mutation, substitution, replay, malformed package and interruption tests.

### M6 — Attestation and admission
Extend the PR #280 pattern only after M5. Sign a predicate whose subject is the exact independently verified Candidate Package digest and whose predicate references verifier evidence. Verify signer/workflow/repository/ref/SHA/subject/policy; add anti-replay/rollback, expiry, rotation and revocation. Signature is not proof of truth.

### M7 — Failure-to-knowledge
Persist reproducible failure records with exact inputs, candidate digest, cause, expected/observed behavior and minimal counterexample. Promote reviewed cases to regression tests; never let unverified failures rewrite canonical rules.

### M8 — Capability evolution and bootstrap
Preserve prior-generation regressions; prove at least one held-out new task unavailable to the prior generation; prohibit mandatory quality/security/integrity regressions. Verifier/trust-root changes require previous trusted verifier + independent checks + explicit authority. Preserve rollback and generation history.

## Acceptance vector

For each milestone use PASS / FAIL / UNKNOWN / BLOCKED and attach exact evidence. Never convert UNKNOWN to PASS. CI is valid only for the exact commit and workflow. A signature proves the signed statement's provenance/integrity, not its semantic truth.

## Exact next action

**M0 first:** refresh live PR/check/review state and search for #278; inspect current main versions of distributed_v09.py, runtime_v06.py, snapshot/derivation code and tests. Produce the integration matrix. Then implement the M1 critical slice in a focused PR from current main. Do not start a parallel capability registry or runtime.

## Session exit / next-agent protocol

Every agent must:
1. read root AGENTS.md, this checkpoint, and GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md;
2. refresh live GitHub state before relying on this snapshot;
3. continue from the first unblocked milestone, not restart inventory;
4. work on a dedicated branch and PR;
5. run focused tests and relevant full workflow on exact HEAD;
6. update this file with new SHA, evidence, status, decisions and one exact next action;
7. update the account initiative registry / append-only journal according to root AGENTS.md when recording the completed transition;
8. never merge without authorization or bypass human/production gates.

## This documentation branch validation

- Application tests: NOT RUN (documentation-only).
- GitHub metadata/file reads: performed on 2026-12-22.
- CI on this branch: UNKNOWN until a workflow run on its exact final SHA.


## Documentation handoff PR

- PR: https://github.com/rtynbirf/genesis-v05/pull/281
- Purpose: documentation-only roadmap and continuation checkpoint.
- State at creation: OPEN · DRAFT; base main; no merge.
- Initial PR HEAD at creation: 526bba37ddbfcfa55970a9b8e20afebfdfcab971. Refresh the live PR head after this checkpoint update.
- Important numbering note: PR #281 is now this documentation PR. The previously discussed isolated-verifier engineering task must use the next available PR number after checking GitHub, not assume #281 remains available.
- Application tests were not run; CI must be checked on the final PR HEAD.


## M0 live refresh — 2026-12-22 (observed)

This appendix supersedes older PR-status snapshots above where they differ. It records only GitHub API observations from this refresh.

### Branch and PR state

- `main` ref: `fa064e74d168beecfed1614256a07dd1f926143d` (unchanged during this inspection).
- `agent/wp01-full-production`: `52eaf9da18911c72bae44f9f126adee0d8a95aad`.
- PR #242: CLOSED + MERGED; head `b5e55bce117768daab60f09021f7b549c8381c9c`. The current `main` contains `runtime_v06.py`; inspect its current implementation rather than assuming the PR branch is still the source of truth.
- PR #269: OPEN, not draft; head `db4e21a1461d565319a832a3dc8f77db4f77d38c`, base `agent/wp01-full-production` at `52eaf9da18911c72bae44f9f126adee0d8a95aad`. It is stacked and must not be merged as a normal main-based PR.
- PR #268: OPEN; head `f6285fe5feeede2b8f1dce249d3dcf3e257fcfc8`, base main.
- PR #270: OPEN · DRAFT; head `525a2dd9483dfe8a0bc46a439f2c1a4630896524`, base main.
- PR #272: OPEN; head `0dbc81fa01e5b7870a519d84022ad2ee293a048c`, base main.
- PR #275: OPEN; head `d179cc7188bc7ae039225159ae4e569dffe3aecd`, base main.
- PR #277: OPEN · DRAFT; head `86623098bbb5be2da927be8d61adea47a6cddf14`, base main.
- PR #279: OPEN · DRAFT; head `147f1e62d0128bb701cbf58779dbfb6334f8968a`, base main.
- PR #280: OPEN · DRAFT; head `7235173359c2958df4ce7fa3bfb9a4f136812232`, base main.
- PR #281 (this handoff): OPEN, not draft; head before this appendix `cdb08a9ed9741324b5a5a0009e15524ac4744fc6`, base main. Not merged.

### Exact-head workflow evidence

The GitHub workflow-runs API returned only the workflow `А ПОЧЕМУ? — agent PR gate` for the following PR heads in this refresh:

| PR | Exact head | Observed run | Result |
|---|---|---:|---|
| #268 | `f6285fe5feeede2b8f1dce249d3dcf3e257fcfc8` | 50828788287 | SUCCESS |
| #270 | `525a2dd9483dfe8a0bc46a439f2c1a4630896524` | 50837045787 | SUCCESS |
| #272 | `0dbc81fa01e5b7870a519d84022ad2ee293a048c` | 50848282450 | SUCCESS |
| #275 | `d179cc7188bc7ae039225159ae4e569dffe3aecd` | 50885213655 | SUCCESS |
| #277 | `86623098bbb5be2da927be8d61adea47a6cddf14` | 50886608399 | SUCCESS |
| #279 | `147f1e62d0128bb701cbf58779dbfb6334f8968a` | 51013905508 | SUCCESS |
| #280 | `7235173359c2958df4ce7fa3bfb9a4f136812232` | 51015878388 | SUCCESS |

These are agent PR-gate runs, **not** evidence that `.github/workflows/genesis-v05-watch.yml` or the full application test suite passed on those heads. Do not relabel them as GENESIS full-workflow PASS.

For PR #281, the observed exact-head run was `51047274055` (`А ПОЧЕМУ? — agent PR gate`, SUCCESS). The application tests were not run and a `genesis-v05-watch` run on this exact PR head was not observed. Therefore full application CI = UNKNOWN, not PASS.

### M1 evidence refinement

- Current `main/runtime_v06.py` is present and includes a persistent artifact registry with content identity, immutable records, a `latest` pointer and parent artifact references. This is the base to extend; do not create another registry.
- PR #275 snapshots claimed task inputs as logical artifact name → artifact ID (`claim_inputs`) and checks that the current artifact IDs still match at completion. Its current diff does not itself bind a derivation ID or a monotonically increasing claim-generation fencing token.
- PR #277 adds derivation records/identity, but its integration with #275, authoritative selected-derivation pointer, stale-worker fencing and derivation-aware invalidation remain review items. Do not treat either PR alone as closing M1.
- PR #279 imports and invokes `verify_release` from `genesis_pipeline_v07.py`; the Judge re-reads release bytes but is still invoked inside the Producer process. It is not an isolated trust domain.
- PR #280's predicate explicitly describes `CI_EXECUTION_OBSERVED`; it does not attest semantic correctness or a verified release Candidate. No successful signed attestation was observed in this refresh.

### Scope and authorization gate

The account-level INIT-GEN-001 entry currently records the “А ПОЧЕМУ?” production freeze and says not to open new work packages outside the main product queue. It identifies the post-#242 engineering sequence as review/integration of real media capability adapters, binary artifact storage and independent media QA. The self-evolution roadmap remains the target architecture, but an independent M1 work package must not silently displace that canonical queue. Reconcile/update the initiative mandate before starting a new cross-cutting M1 PR. Do not alter production assets or bypass the project-wide freeze.

### M0 disposition and next action

- M0: **PARTIAL / IN PROGRESS**. Live PR/ref state and selected diffs/check runs were refreshed. Full review-thread inventory, #278 issue/PR resolution, complete component→tests→evidence mapping and all changed-file audits remain outstanding.
- M1 implementation: **BLOCKED pending scope reconciliation** with the account-level INIT-GEN-001 queue; technical design is sufficiently specific, but no code change is authorized by this inventory alone.
- Next action: reconcile the canonical initiative queue and then continue the first authorized engineering slice. If M1 is explicitly retained as the next slice, implement it as one focused PR based on the then-current `main`, integrating #275/#277 semantics into the existing SQLite runtime and adding combined stale-input, same-content re-derivation, stale-worker and recovery tests.

