# AAPS-MCR-REC-003 — Master Cycle Recovery Operation

**Date:** 2026-12-17  
**Status:** ACTIVE RESEARCH PLAN; NO CANONICAL PROMOTION  
**Execution branch:** `aaps/source-search-reconciled-current-main-2026-12-17`  
**Scope:** Historical recovery + ecosystem capability mapping

## 1. Mission

Recover AAPS architecture from distributed evidence rather than assuming that a single file named Master Cycle Registry must exist. Search source repositories, branches, tags, commits, pull requests, documents, implementation artifacts and retained conversation history. Reconcile results by provenance and content.

This operation does not authorize production execution, task dispatch, run-history writes, signoff, release, or changes to artistic canon.

## 2. Evidence classes

Every candidate is assigned exactly one current evidence class. The class describes what the evidence is, not whether the content is desirable or technically mature.

| Class | Meaning | Minimum evidence |
|---|---|---|
| ORIGINAL | The source artifact is identified as the originating specification or authoritative record | Exact repository, path, immutable commit/blob, and explicit evidence of authority or canonical designation |
| HISTORICAL | A prior version, implementation, decision, or commit is found, but current authority is not established | Exact repository, path, branch/tag/commit/blob and observed content |
| RECONSTRUCTED | A claim or artifact is assembled from multiple identified sources | Source-by-source traceability, reconciliation notes, unresolved conflicts and explicit non-canonical label |
| UNKNOWN | Evidence is absent, inaccessible, ambiguous, or insufficient | Search scope and reason for uncertainty recorded |

No automated status promotion. A source may be ORIGINAL for its own system and still only HISTORICAL evidence when considered as a possible AAPS integration input.

## 3. Workstreams

### WS1 — Repository forensics

- Inventory accessible repositories and repository metadata.
- Enumerate available branches, tags, PRs and commit history where connector capabilities permit.
- Search likely filenames and content signatures, including renamed/moved artifacts.
- Record access/index limitations and exact scope. Do not equate search-index absence with repository absence.
- For each located file, preserve immutable commit/blob identity and content hash where available.

### WS2 — Distributed specification discovery

Search by both cycle IDs and semantic artifacts, including:
- Composition Blueprint / composition plan / composition primitives;
- Camera Package / camera plan / lens and framing decisions;
- Storyboard Package / Animatic Package / timing and shot sequence;
- Visual Generation / generation brief / visual asset package;
- Visual Bible / style bible / visual rules;
- Character Identity / identity score / character bible;
- Style Identity / style score / style constraints;
- Layout & Blocking / spatial layout / blocking plan.

Search terms are discovery hints, not proof that a similarly named artifact belongs to AAPS.

### WS3 — Cross-system capability mapping

Inspect SINGULYAR, GENESIS, COMMONS and other connected ecosystem repositories. For every candidate capability record:
- owning system and exact source location;
- observed behavior and interface;
- maturity/evidence status;
- data formats and compatibility;
- permissions, side effects and safety boundaries;
- reuse/adapt/wrap/duplicate recommendation with rationale.

Reuse is preferred only after interface, ownership, lifecycle and security checks. A visual prototype or documentation-only tool is not presumed production-ready.

### WS4 — Conversation archaeology

Extract decisions from retained conversation artifacts and prior records. Preserve exact wording when possible, provenance pointer, date/context, and confidence. Mark all such material CHAT-RECOVERED unless independently corroborated by an authoritative source. Do not fill missing schema fields by convention.

### WS5 — Canonical reconciliation

For each candidate, compare all versions by immutable source identity and content. Record:
- authority and version chronology;
- semantic and structural diffs;
- conflicts and supersession evidence;
- confirmed inputs/outputs and their schema versions;
- owner, consumer, acceptance criteria and lifecycle;
- confidence and unresolved gaps.

Only explicitly authoritative, corroborated sources can support canonical registry entries. Reconstructed material remains separate until reviewed and accepted under a recorded decision.

## 4. Deliverables

1. Evidence ledger with source locators, classes, hashes and claims.
2. Repository and artifact inventory, including negative-search scope.
3. Per-cycle dossiers for C12, C13, C14, C16, C17, I74, I75 and F28.
4. Ecosystem capability catalog and owner map.
5. Version and decision chronology.
6. Contract inventory (inputs, outputs, schemas, validation and lifecycle).
7. Dependency graph with every edge source-labelled and confidence-rated.
8. Duplicate/overlap register and reuse/adaptation plan.
9. Canonical MCR only when evidence and governance requirements are satisfied.

### 4.1 Per-cycle dossier status (2026-12-17)

The first recovery dossier set is now committed under AAPS/cycles/ and indexed from AAPS/README.md:

| Cycle | Dossier | Evidence boundary |
|---|---|---|
| C12 | C12_composition_design_engine_recovery_dossier.md | CHAT-RECOVERED acceptance; Crystal is HISTORICAL reuse evidence only; original C12 contract UNKNOWN |
| C13 | C13_camera_cinematography_recovery_dossier.md | CHAT-RECOVERED ACCEPTED / LOCKED; original camera contract UNKNOWN |
| C14 | C14_storyboard_animatic_recovery_dossier.md | CHAT-RECOVERED ACCEPTED; reported 16-section / 12-operation / 13-output counts remain unverified against the original |
| C16 | C16_visual_generation_reve_recovery_dossier.md | CHAT-RECOVERED ACCEPTED / LOCKED; original generation contract UNKNOWN |
| C17 | C17_visual_bible_recovery_dossier.md | CHAT-RECOVERED ACCEPTED; machine contract reported DRAFT, not recovered |
| I74 | I74_character_identity_recovery_dossier.md | CHAT-RECOVERED ACCEPTED / LOCKED; immutable identity laws preserved, exact schema UNKNOWN |
| I75 | I75_style_identity_recovery_dossier.md | CHAT-RECOVERED ACCEPTED / LOCKED; verbatim six-law text and thresholds UNKNOWN |
| F28 | F28_layout_scene_blocking_recovery_dossier.md | REGISTERED (reported); reconstructed inputs/outputs, original operations and acceptance UNKNOWN |

These dossiers are recovery records, not replacement specifications. No cycle status is promoted; no executable DAG edge, schema, duration, production gate or release permission is created by this set. C13/C14/C16/C17/I74/I75/F28 remain dependent on locating their original specifications and immutable source identities.

## 5. Execution order

1. Freeze current bounded-search findings; do not repeat identical searches without a changed query, source surface, or new lead.
2. Verify high-value concrete leads (starting with SINGULYAR `rumu` composition and LADOM artifacts).
3. Inspect capability owners and implementation maturity before proposing AAPS integration.
4. Recover per-cycle statements from retained history and current AAPS decision records.
5. Run targeted searches for each remaining gap.
6. Reconcile candidates and publish source-labelled dossiers.
7. Propose canonical MCR changes separately for human review.

## 6. Current lead: SINGULYAR rumu

A LADOM composition studio HTML file was successfully retrieved from:
- Repository: `rtynbirf/singulyar`
- Ref: `rumu`
- Path: `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/reve_sdk_delivery/ladom-composition-studio.html`
- Blob SHA: `be21a670aff295d8376705b5f707b23dc7ccaf79`

Observed source describes a local browser prototype for composition-region editing. It includes a square canvas, movable/resizable regions, region labels/prompts, normalized bounding boxes, JSON import/export and local project state. The file explicitly states that the API is not connected, the JSON is not guaranteed to be compatible with the Reve SDK wire format, and the prototype does not generate images or send data to a network.

The separately cited `БИБЛИОТЕКИ/кристалл/composition.mjs` lead is now **verified** through the repository contents endpoint and recursive tree:
- Repository: `rtynbirf/singulyar`
- Ref: `rumu`
- Path: `БИБЛИОТЕКИ/кристалл/composition.mjs`
- Blob SHA: `93060a6bad4834e029cb71f6a3e12272521fd79e`
- Adjacent files: `README.md`, `crystal-core.mjs`, `journal.mjs`, `bridges.mjs`, `space.schema.json`, `ЯДРО_SHA256SUMS.txt`
- Test: `ИНСТРУМЕНТЫ/test_composition.mjs`, blob SHA `879308f9e856f3abd7c89c96b9d4e8e8716a18d5`

The Crystal README explicitly classifies `composition.mjs` and `space.schema.json` as **non-normative extensions**, separate from the normative core trio. It describes the composition module as a primitive registry, human-intent vocabulary, Space Manifest composition/validation and states that `test_composition.mjs` is 12/12. The test source contains 12 Node test cases covering composition, human authority, explicit persistence choice, visible fallback, unknown-intent refusal and extension without editing the core.

The module itself labels version 0.1.0 as an overlay, not normative; it says it does not modify `crystal-core.mjs`, `journal.mjs` or the schema. Its manifest remains in state `предложено`; a human decides whether to adopt it. The adjacent `space.schema.json` calls itself a non-normative draft, and the README says there is no runtime environment executor, the intent vocabulary is local, and the JSON schema is not validated by a schema library.

**Evidence correction:** the earlier UNKNOWN was caused by a path-resolution failure, not file absence. Replace that UNKNOWN with HISTORICAL for the exact source artifact. The README's 12/12 is a repository-reported test result; this audit has inspected the test source but has not executed it independently.

The source is relevant to composition primitives and reuse-first architecture, but it is not evidence of an AAPS C12 specification, a complete AAPS composition contract, or production-ready execution.

### 6.1 Provenance result: Crystal Composition Engine

The path-specific history on the pre-reset rumu ref identifies the first located introduction of БИБЛИОТЕКИ/кристалл/composition.mjs:

- Introduction commit: 02eafe398088f83a6e39c0e8c88fab5079615ccd, 2026-10-06 09:30:58 UTC, titled СВОД v1.37.0.
- Its diff adds composition.mjs as a new 221-line file and announces Composition Engine v0.1 plus space.schema 0.1.
- Parent commit: 0dc4f93e133f325a1dc57fd82432ea9b00c11972; its complete 729-entry tree does not contain composition.mjs, space.schema.json or test_composition.mjs.
- Introduction tree: edc5b4b760a7e338098d95abe90ace8463b92338; complete 736-entry tree contains composition.mjs at blob 93060a6bad4834e029cb71f6a3e12272521fd79e.
- The pre-reset rumu commit c590c6c9ff1ca8c2c1791df87f29238f701a5226 (2026-11-08) has tree 66c8873a7df82a1185cd453e3e40c9b71cd6a724, also containing the exact same blob.
- The 2026-11-09 clean-history commit 0803434013bf1286c222cdf5d05e6094b3c21d4b states that the live tree was copied bit-for-bit from the pre-reset tree. Current rumu retains the same blob.

This brackets the first located introduction to the SINGULYAR СВОД v1.37.0 commit. It is not proof that no earlier copy existed outside this repository history. The introduction commit is unsigned; the repository's 12/12 test claim remains reported evidence, not an independently executed PASS.

**AAPS boundary:** this provenance establishes a historical SINGULYAR capability, not an AAPS C12 specification or integration. The recovered C12 Composition Blueprint and SINGULYAR space.manifest have no verified field-level mapping, owner/consumer link, or lifecycle equivalence. Keep C12 incomplete and the Crystal module as a reuse candidate only.

## 7. Safety and governance

- AAPS integrates contracts; COMMONS performs graph analysis only; GENESIS owns production pipeline, gates and signoffs.
- GENESIS G0–G7 are not AAPS cycle IDs.
- No inferred dependency edge becomes executable without source evidence and review.
- No dispatch, production mutation, run-history write, signoff, release authorization, asset/render/upload or release action is permitted by this research operation.
- No merge to `main` without explicit approval.

## 8. Stop conditions

A search task is complete when its defined source surface and query set have been recorded and no new lead is produced. Re-run only when there is a materially new lead, newly accessible repository surface, exact path, or changed query strategy. Unresolved evidence is reported as UNKNOWN with scope, not hidden by repeated searches.

**Decision:** proceed with distributed recovery and ecosystem mapping. Do not restart the same broad MCR filename search.
