# AAPS-MI-012 — Evidence-Labelled Capability Reuse & Gap Disposition

**Date:** 2026-12-18  
**Status:** SCOPED SOURCE-VERIFIED BASELINE / NO NEW ENGINE AUTHORIZED  
**Machine-readable map:** `AAPS/architecture/ecosystem_capability_reuse_map.v0.1.0.json`

## 1. Decision

The next AAPS build step is not a new QA, narrative, world, orchestration, agent or human-communication engine. The inspected ecosystem already has authoritative owners for several cross-cutting mechanisms. AAPS should compose their outputs through versioned, read-only adapters and own only animation-domain contracts, cross-cycle mapping and impact analysis that are not owned elsewhere.

This audit is scoped to the source files listed below. It is not a full audit of all 91 repositories, a license clearance, or proof that every candidate is production-ready.

## 2. Capability disposition

| Capability | Existing owner | Evidence state | AAPS disposition |
|---|---|---|---|
| Project-specific production gates and acceptance | GENESIS / apo-chemu | Source inspected; clean-checkout observation CI passed | Consume source verdicts; never clone G0–G7 |
| Evidence integrity proofs | POLYMATH OS | Source inspected in MI-010; runtime/license review remains | Preserve verifier, verdict and skipped/failed states through an adapter |
| Human consent and communication transport | SINGULYAR ·53 / Contracts V1 | Contract and schema inspected; not integrated | Adapt consent-aware notification/handoff only; meaning remains transport-neutral |
| Generic dependency graph mathematics | COMMONS taskgraph | Pinned adapter runtime contract CI passed | Use existing taskgraph; no second DAG solver |
| Durable execution / agent runtime | POLYMATH OS | Candidate identified; AAPS runtime selection not verified | Do not create another generic agent runtime; defer execution authority |
| Narrative model | AAPS NAR-022 | Research specification only | Keep Story, Plot and Narrative distinct; canonical production contracts remain open |
| Persistent world state and rules | AAPS WM-012 / WLD-023 | Research specification only | Do not claim a donor engine; audit existing asset/state stores before implementation |
| Cross-cycle quality impact | AAPS integration boundary | Gap remains unverified pending canonical cycle I/O contracts | Map and propagate impact only after cycle ownership/contracts are reconciled |

## 3. Source evidence

### GENESIS — production quality owner
- `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md`
- `GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py`
- AAPS read-only snapshot composer: `AAPS/integrations/genesis/build_aaps_snapshot.py`
- CI run [50265428925](https://github.com/rtynbirf/genesis-v05/actions/runs/50265428925), successful; snapshot artifact uploaded and digest recorded in MI-011.

### COMMONS — generic graph owner
- `rtynbirf/commons` at pinned commit `7e2020a686d4e167aefd5b1be296558574d8091d`
- `specs/SPEC-0011-taskgraph.md`, `taskgraph/sweep.py`
- AAPS adapter: `AAPS/integrations/commons_taskgraph_adapter.py`
- Runtime contract CI run [50244597409](https://github.com/rtynbirf/genesis-v05/actions/runs/50244597409), successful.
- COMMONS taskgraph is a planning/math library, not an animation judge, cycle registry, or production approval authority.

### SINGULYAR — human communication and consent patterns
- Repository `rtynbirf/singulyar`, branch `rumu`
- `ДОКУМЕНТЫ/ПОЛИМАТ_ВИТОК_3/СВЯЗЬ_ЧЕЛОВЕКА/v1.0-final/spec/04-ADAPTER-CONTRACT.md`
- `БИБЛИОТЕКИ/рантайм-намерений/schemas/evidence.schema.json`
- `БИБЛИОТЕКИ/кристалл/composition.mjs` and `ИНСТРУМЕНТЫ/test_composition.mjs` (see MI-003/004).
- Reuse the contract patterns, not karaoke-domain behavior. Contract inspection is not proof of production E2EE or approval of a code dependency.

### POLYMATH OS — audit and execution candidates
- `runtime/src/proven_audit.py`
- `runtime/schemas/evidence.schema.json`
- Evidence and limitations recorded in MI-005 and MI-010. Do not copy its evidence schema into AAPS or promote a skipped audit to PASS.

### AAPS domain models
- `NAR-022`: research model distinguishes Story / Plot / Narrative.
- `WM-012` and `WLD-023`: research model for world rules, persistence and continuity.
- These documents establish design intent, not the existence of a production runtime or canonical cycle I/O contract.

## 4. No-duplicate rules

1. GENESIS remains the authority for project-specific gates, artifacts and human acceptance.
2. COMMONS remains the authority for its generic taskgraph implementation.
3. POLYMATH OS remains the authority for its execution and proven-audit mechanisms.
4. SINGULYAR remains the authority for its human communication/consent transport.
5. AAPS owns animation-specific cycle contracts, source-to-cycle mappings and cross-system integration.
6. AAPS may aggregate evidence but may not rewrite donor verdicts, infer human signoff, or turn a plan into permission to execute.
7. AAPS may define narrative/world interfaces only after checking existing source owners and recovering canonical cycle contracts.

## 5. Confirmed integration result

The GENESIS → AAPS read-only path now:
- normalizes the actual production manifest;
- inventories and fingerprints every referenced evidence file;
- builds one joined snapshot with a shared source-manifest fingerprint;
- publishes the snapshot as a run-scoped CI artifact only after checks pass.

Historical baseline run from MI-011 (2026-12-18): [50265428925](https://github.com/rtynbirf/genesis-v05/actions/runs/50265428925). Artifact ID `17211538755`; digest `sha256:a1f25c99f9d41cef790c5866ed727445b1bab51e4954e2e7294d7cc07c8ac0b3`; 30-day retention. Details in MI-011.

## 6. Remaining engineering gates

- Reconcile the canonical authored AAPS v1.0 design baseline in [PR #71](https://github.com/rtynbirf/genesis-v05/pull/71) against the historical reconstruction; separately continue searching for the original historical MCR and original specifications. Authored baseline is not a recovered original.
- Audit POLYMATH OS executor permissions, retry/idempotency and rollback boundaries before selecting any execution adapter.
- Audit rights, license and runtime compatibility for every proposed code-level reuse.
- Keep narrative/world runtime gaps UNVERIFIED until source-tree and test evidence support a conclusion.

## 7. Acceptance

- [x] Record authoritative owners and no-duplicate boundaries for inspected capabilities.
- [x] Add machine-readable reuse map with source paths and evidence states.
- [x] Link successful GENESIS and COMMONS runtime integration evidence.
- [x] Locate and inspect the canonical authored AAPS v1.0 baseline in PR #71; verify the recorded owner delegation, canonical registry flags and production-disabled boundary. Its validator passed on tested HEAD `845bf570a5f33beb379f4db35d92a2e0e0272ed6`; current PR #71 remains Draft/unmerged and has no independent reviews.
- [ ] Recover the original historical Master Cycle Registry and reconcile original specifications/fields against the authored baseline.
- [x] Run end-to-end read-only GENESIS snapshot → COMMONS planning dry-run (CI run 50626951651; exact HEAD `02d5035dd0afb9ff6bf3a067684f36b81c7e080f`; artifact `17366656111`).
- [ ] Complete license/runtime review for code-level donors.
- [ ] Obtain explicit human approval before any write-capable production integration.

**Conclusion:** reuse first, adapt second, build only proven gaps. The read-only GENESIS → COMMONS planning bridge is now implemented and clean-checkout verified. It is a dependency-order proposal only, not a scheduler or executor. Next safe work is historical-original MCR discovery and field-level reconciliation against the already-authored canonical design baseline; any write-capable production integration remains blocked pending implementation conformance and project-level approval.

## 8. Verified end-to-end read-only production plan — 2026-12-20

Implementation PR: [genesis-v05#233](https://github.com/rtynbirf/genesis-v05/pull/233)

Exact tested HEAD: `02d5035dd0afb9ff6bf3a067684f36b81c7e080f`.

Workflow: [AAPS GENESIS read-only integration, run 50626951651](https://github.com/rtynbirf/genesis-v05/actions/runs/50626951651) — **success**. The same HEAD also passed the protected GENESIS watch workflow [run 50626951643](https://github.com/rtynbirf/genesis-v05/actions/runs/50626951643), including the original 31 tests, fixed-point, Operator Genesis, Reconcile and fail-closed witness checks.

Observed from the actual source tree:
- 4 GENESIS products; 32 G0-G7 gate records.
- 111 evidence references; 88 unique present evidence files; 0 missing or empty.
- For `apo-chemu-001`, COMMONS produced the exact documented sequence G0→G7 (8 tasks, 7 explicit dependencies).
- Source statuses were independently compared to the GENESIS snapshot and preserved: PASS for all eight gates at this source revision.
- Gate-order semantics were checked against the exact hashed `PRODUCTION_GATES_G0_G7.md` contract.
- Scheduling remained disabled; `critical_path = null`; no durations were inferred; no task execution, source mutation or human approval was inferred.

Published run artifact: ID `17366656111`, 14,315 bytes, SHA-256 `8ba2c7110ea58968bcda9899667c8a235c59fb7883f3dfb03d99ed4ffa31a3f1`, 30-day retention.

This closes only the read-only planning bridge acceptance item. Historical-original MCR recovery/reconciliation, license/runtime review of other donors and approval for any write-capable integration remain OPEN. The authored baseline is visible in PR #71 (current branch HEAD `e130a476663cfb6e8957375ec9ab3ab298911553`), but that PR remains Draft/unmerged; its AAPS contract validator and seven-test suite were observed passing on tested HEAD `845bf570a5f33beb379f4db35d92a2e0e0272ed6`.
