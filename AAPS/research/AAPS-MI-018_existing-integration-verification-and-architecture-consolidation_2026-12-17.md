# AAPS-MI-018 — Existing Integration Verification & Architecture Consolidation

**Date:** 2026-12-17  
**Status:** STATIC SOURCE AUDIT COMPLETE; RUNTIME CI BLOCKED BY WORKFLOW APPROVAL  
**Branch:** `aaps/source-search-reconciled-current-main-2026-12-17`  
**PR:** https://github.com/rtynbirf/genesis-v05/pull/45

## 1. Purpose

Continue mechanism-first development without creating another duplicate subsystem or another inventory document that merely repeats MI-001/002/015/016. This pass reconciles the current AAPS tree, existing integration code, reuse registry, research dossiers and the actual GitHub Actions state.

## 2. Current repository facts

A recursive tree read of the branch returned 572 entries with `truncated=false`. The current tree already contains:
- AAPS research dossiers NAR-022, WLD-023 and PROD-024;
- mechanism audits MI-001, MI-002 and MI-015/016/017;
- recovery dossiers for C12, C13, C14, C16, C17, I74, I75 and F28;
- a machine-readable partial reconstruction registry;
- a machine-readable reuse registry;
- artifact ownership/interface map;
- read-only GENESIS and COMMONS adapters;
- AAPS registry validator and unit tests;
- GitHub Actions workflow `.github/workflows/aaps-registry.yml`.

This is a material correction to any impression that AAPS has no integration implementation yet. Source code and contracts already exist; the remaining question is runtime verification and contract maturity, not starting implementation from zero.

## 3. Existing architecture — consolidated responsibility map

| Concern | Existing owner/source | AAPS responsibility | Current boundary |
|---|---|---|---|
| Production gates, gate evidence and release block | GENESIS G0–G7, pipeline manifest and validator | Read-only observation and evidence aggregation | PASS is not human signoff; no mutation/release |
| Generic dependency graph mathematics | COMMONS TaskGraph SPEC-0011, pinned commit | Supply source-labelled graph for analysis | No AAPS cycle semantics, dispatch or invented duration |
| Human intent, communication meaning, capability and consent | SINGULYAR Contracts V1, Adapter OS, ·53 adapter contract | Future review/notification adapter consumer | No live send before security/consent verification |
| Declarative composition primitives | SINGULYAR Crystal `composition.mjs` | Architectural reference for possible composition adapter | Non-normative; not C12 contract; no execution |
| Persistent world and scene state | WM-012; WLD-023 research extension | Preserve a single world-state owner | WLD-023 must not become a duplicate world engine |
| Story causality and viewer information order | NAR-022 research dossier | Reference world/character facts through contracts | No duplicate world state, character memory or edit timeline |
| Character identity and personality | I74 recovery dossier / CI-021 research | Keep immutable visual identity separate from psychology | Original I74 schema still UNKNOWN |
| Production coordination | PROD-024 research plus existing GENESIS/COMMONS/POLYMATH mechanisms | Thin coordination/observation layer if approved | No new scheduler, generic DAG engine or autonomous super-agent |
| Quality | GENESIS gates + domain-specific checks | Evidence coverage view, not a universal QA engine | Domain owners own criteria; human signoff remains separate |

This table is a consolidation of current source records, not an approved canonical cycle-to-cycle dependency graph.

## 4. Static integration review

### 4.1 GENESIS read-only adapter

Files:
- `AAPS/integrations/genesis/read_only_adapter.py`
- `AAPS/integrations/genesis/test_read_only_adapter.py`

The committed tests cover normalization of a source pipeline manifest, preservation of signoff separation, rejection of unknown statuses, missing gates and malformed evidence. The adapter is explicitly read-only.

**Status:** source inspected; tests authored; this pass did not execute them.

### 4.2 COMMONS TaskGraph adapter

Files:
- `AAPS/integrations/commons_taskgraph/adapter.py`
- `AAPS/integrations/commons_taskgraph/README.md`

The adapter pins COMMONS TaskGraph to a full commit and checks expected source identity. It accepts explicit graph input and keeps execution authorization false. The graph solver remains the owner of generic graph mathematics.

**Status:** source inspected; exact pinned runtime checkout and tests not executed in this pass.

### 4.3 Registry validation

File:
- `AAPS/tools/validate_registry.py`

The validator explicitly enforces `canonical=false`, `status=PARTIAL`, required source locator fields, unique cycle IDs, controlled status/confidence vocabularies, and the rule that reported acceptance/proposal/registration cannot be silently promoted.

**Status:** source inspected; runtime not executed in this pass.

## 5. CI result — exact current state

Workflow:
- `.github/workflows/aaps-registry.yml`
- workflow name: `AAPS Registry Tooling`
- runs registry validation, AAPS unit tests with pinned COMMONS checkout, and Python compileall.

PR #45 current observed head:
- branch: `aaps/source-search-reconciled-current-main-2026-12-17`
- head SHA: `fd90582cbeb2ba2de89ede3d994cd137bf703bd4`
- PR state: OPEN, DRAFT
- comparison to `main`: 76 commits ahead, 0 behind.

GitHub Actions run:
- run ID: `50151516564`
- event: `pull_request`
- workflow: `AAPS Registry Tooling`
- conclusion: `action_required`
- jobs endpoint returned an empty job list.

This is **not a test failure and not a test pass**. GitHub has not executed the job steps for this run because the workflow is awaiting required approval/action. No rerun or permission bypass was attempted. The next runtime-verification step requires the repository owner to approve the pending workflow run in GitHub Actions (if GitHub presents that control), or adjust the repository's workflow approval policy. Do not describe the suite as green until a completed run has successful jobs.

## 6. Documentation/index consistency issue

The current AAPS README lists the same AAPS-MI-013 Crystal composition assessment twice under two slightly different labels. The underlying document is one file and one source assessment. Consolidate the duplicate navigation row; do not create a second MI-013 identity.

## 7. Immediate sequence

1. Consolidate the duplicate README row for MI-013.
2. Obtain GitHub Actions approval for the existing AAPS Registry Tooling workflow.
3. Review actual job output; fix only reproducible failures, preserving source ownership.
4. Record test command, pinned source SHA, Python version, exit code and workflow run URL.
5. If CI passes, move to the next adapter boundary: read-only observation of SINGULYAR/COMMONS contracts, not live communication or production dispatch.
6. Keep canonical MCR and original cycle schemas UNKNOWN until authoritative source artifacts are found.

## 8. Non-goals and safety

This pass does not:
- merge PR #45;
- promote any reconstructed cycle to canonical;
- create a new Quality Engine, generic DAG engine, communicator, scheduler or world-state engine;
- send human notifications;
- dispatch production work or alter GENESIS;
- infer signoff from technical PASS;
- generate ETAs from missing durations.

**Conclusion:** AAPS already has a meaningful amount of integration scaffolding. The highest-value next action is to get the existing verification workflow actually running and use its real failures/results to guide minimal corrections. Building more architecture before this gate is cleared would be premature.
