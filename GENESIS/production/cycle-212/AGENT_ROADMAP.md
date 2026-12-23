> **SUPERSEDED AS MASTER PLAN:** this directory covers only source items 001–212 (the first 8 stages). The authoritative scope is now all 1,585 source items across 71 stages plus 25 cross-cutting systems. Continue using this 212-item work as the initial subset; do not treat it as the full production cycle. Master plan: [FULL_ROADMAP_1585.md](../full-cycle-1585/FULL_ROADMAP_1585.md). Full catalogue: [SOURCE_ITEMS_001_1585.md](../full-cycle-1585/SOURCE_ITEMS_001_1585.md). Registry: [full_cycle_registry_1585.json](../full-cycle-1585/full_cycle_registry_1585.json).

> **SUPERSEDED AS MASTER PLAN (2026-12-19):** this directory covers only source items 001–212 (the first 8 stages). The authoritative scope is now all 1,585 source items across 71 stages plus 25 cross-cutting systems. Continue using this 212-item work as the initial subset; do not treat it as the full production cycle. Master plan: [FULL_ROADMAP_1585.md](../full-cycle-1585/FULL_ROADMAP_1585.md). Full catalogue: [SOURCE_ITEMS_001_1585.md](../full-cycle-1585/SOURCE_ITEMS_001_1585.md). Registry: [full_cycle_registry_1585.json](../full-cycle-1585/full_cycle_registry_1585.json).

# GENESIS — Agent Roadmap: production cycle items 001–212

**Repository:** `rtynbirf/genesis-v05`  
**Integration PR:** https://github.com/rtynbirf/genesis-v05/pull/146  
**Integration branch:** `feat/production-cycle-212-engine`  
**Authoritative source:** `SOURCE_ITEMS_001_212.md`  
**Orchestration engine:** `engine.py`

## 1. Mission

Turn the first 212 numbered production items into a working, testable, evidence-backed production mechanism. Agents implement executable Python modules, machine-readable contracts, tests, and documented artifacts; they do not merely write descriptions.

The source catalogue contains **1,585 items overall**. This work package is explicitly the first **212** items (stages 1–8), not the entire 1,585-item catalogue. Never describe 212 as the total source size.

## 2. Parallel work allocation

| Work package | Owner role | Source range | Stage | Main deliverable | GitHub task | Task |
|---|---|---:|---|---|---|---|
| WP01 | Production architect | 001–030 | Project formation and production strategy | Project Charter + production-control contracts | [Issue #151](https://github.com/rtynbirf/genesis-v05/issues/151) |
| WP02 | Research & rights analyst | 031–050 | Research and source material | Research Package + provenance/rights register | [Issue #152](https://github.com/rtynbirf/genesis-v05/issues/152) |
| WP03 | Concept designer | 051–069 | Idea and concept | Concept Package + concept decision record | [Issue #153](https://github.com/rtynbirf/genesis-v05/issues/153) |
| WP04 | Story editor / dramaturg | 070–098 | Story and dramaturgy | Story Outline, Treatment, Story Bible | [Issue #154](https://github.com/rtynbirf/genesis-v05/issues/154) |
| WP05 | Screenwriter | 099–125 | Script development | Versioned screenplay + scene contracts | [Issue #155](https://github.com/rtynbirf/genesis-v05/issues/155) |
| WP06 | Production analyst | 126–149 | Script breakdown and production analytics | Shot List, Asset Breakdown, Production Breakdown | [Issue #156](https://github.com/rtynbirf/genesis-v05/issues/156) |
| WP07 | Director / visual development | 150–170 | Directorial concept and visual language | Visual Direction Bible + style-frame brief | [Issue #157](https://github.com/rtynbirf/genesis-v05/issues/157) |
| WP08 | Character design lead | 171–212 | Character development | Character Identity Packages + design acceptance evidence | [Issue #158](https://github.com/rtynbirf/genesis-v05/issues/158) |
| INT | Integration engineer | Cross-cutting | Engine, DAG, registry, CI, adapters | Integrated executable workflow | [Issue #159](https://github.com/rtynbirf/genesis-v05/issues/159) |
| QA | Independent test engineer | Cross-cutting | Acceptance, regression, evidence | Independent verification report | [Issue #160](https://github.com/rtynbirf/genesis-v05/issues/160) |

Exact item titles are in the source catalogue and must be copied verbatim into each item record.

## 3. Execution order and parallelism

- WP01 is the first dependency gate. Its Project Charter, decision rights, identifiers, versioning and acceptance contracts establish the common operating environment.
- WP02 and WP03 may begin in parallel after WP01 publishes the research brief and concept input contract. WP02 owns evidence and rights status; WP03 owns creative alternatives and concept selection.
- WP04 starts when the concept has an explicit approval record. WP05 starts from an approved story structure; script revisions remain versioned.
- WP06 starts as soon as a reviewable screenplay exists; it may prepare a provisional breakdown, but final estimates require the approved screenplay.
- WP07 may work in parallel with WP04–WP06 on visual language, but it must consume approved concept/story constraints and publish a versioned visual bible.
- WP08 may prototype character directions in parallel with WP07; final identity packages must conform to the approved visual direction and story requirements.
- INT maintains the dependency graph and merges work packages. QA tests each package as it arrives and runs the full regression suite before the integration PR is marked ready.
- Actual source stage boundaries are uneven: 001–030, 031–050, 051–069, 070–098, 099–125, 126–149, 150–170, 171–212. Never divide the source into equal 30-item batches.

## 4. Agent operating contract

Every agent must:
1. Read `AGENT_CONTRACT.md` and the exact source range before coding.
2. Claim one WP issue; work only inside its assigned source range and owned paths.
3. Preserve exact source wording and stable IDs `GEN-PROD-NNN`.
4. Implement deterministic, typed, importable Python; no hidden network calls or fabricated facts.
5. Provide one specification, one executable module, example input/output, and automated tests for each implemented item (or explain why a source item is a human-only gate and provide a structured approval contract).
6. Declare dependencies, inputs, outputs, failure modes, acceptance criteria, retry policy and human-approval requirements.
7. Emit machine-readable evidence. No item is DONE without passing validation, output hashes and required human attestation.
8. Add tests for normal, missing, invalid, boundary, dependency and failure cases.
9. Never edit shared `engine.py`, `ALGORITHM_REGISTRY.json`, CI workflow, or another WP's files. INT owns shared-file changes.
10. Report blockers as structured facts: exact file/line, reproduction, impact, proposed safe resolution. Do not invent blockers or mark unverified work complete.

## 5. Required package layout

Each work package owns `work_packages/WP01_project_strategy/` (and the corresponding WP02–WP08 directory). Within it:
- `README.md` — scope, decisions and run instructions;
- `items/GEN-PROD-NNN/spec.md`, `algorithm.py`, `example_input.json`, `example_output.json`, `test_algorithm.py`;
- `evidence/manifest.json` — source hash, output hashes, test result, agent/model/version, commit SHA, reviewer and status.

Use existing project conventions where they are stronger; do not duplicate an existing module merely to satisfy this layout. Existing items 001–013 must be audited and reconciled, not overwritten blindly.

## 6. Definition of Done

A work package is DONE only when every source ID in its range has an explicit disposition: `IMPLEMENTED`, `HUMAN_GATE`, `NOT_APPLICABLE_WITH_REASON`, or `BLOCKED_WITH_EVIDENCE`; every IMPLEMENTED item has runnable code, specification, examples and tests; every HUMAN_GATE has an approver role and auditable decision schema; dependencies form a valid DAG; tests pass locally and in GitHub Actions; evidence binds the exact source SHA-256 and output SHA-256; an independent reviewer accepts the package.

A green syntax check alone is not acceptance. CI must run unit/contract tests and report the exact commit SHA.

## 7. Integration and release sequence

1. WP01 defines shared contracts and IDs.
2. Specialist WPs deliver independently in parallel where the DAG permits.
3. INT reviews API compatibility, merges packages, updates the canonical registry and dependency overlay, and fixes orchestration.
4. QA runs unit, contract, integration, regression and source-integrity checks.
5. The production engine generates the ready queue from dependencies and evidence, not hard-coded sequential assumptions.
6. Human gates remain blocked until an authorized person approves them.
7. PR #146 remains Draft until all 212 items have dispositions, all required code/tests are present, CI is green, and the independent report is attached.

## 8. Immediate engineering defect

The current engine uses `STAGE_SIZE = 30`, which incorrectly treats every stage as 30 items. INT must replace this with an explicit range map and add tests for all seven stage transitions before agent dispatch.

## 9. Progress reporting

Each agent posts only: source IDs completed/total in its WP; commit SHA and PR link; tests run and result; evidence manifest path; unresolved blockers and next action.

Progress is calculated from accepted source IDs with evidence, not from files created.

## 10. Dispatch status and limitation

Ten concrete GitHub work issues have been created (#151–#160). They are intentionally unassigned: this connected GitHub integration can create repository artifacts and issues, but it does not expose a coding-agent execution/assignment endpoint. Therefore this setup makes work claimable and non-overlapping; it does not falsely claim that external agents have already started. Once a coding agent is available in the repository, assign one issue to one agent and let it open its isolated branch/PR under the contract above.
