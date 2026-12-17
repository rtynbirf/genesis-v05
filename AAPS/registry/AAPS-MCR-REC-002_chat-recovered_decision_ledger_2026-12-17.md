# AAPS-MCR-REC-002 — Chat-Recovered Decision & Provenance Ledger

**Date:** 2026-12-17  
**Status:** CHAT-RECOVERED EVIDENCE; NOT CANONICAL; NOT AN EXECUTABLE REGISTRY  
**Workspace:** `rtynbirf/genesis-v05/AAPS/`  
**Basis:** retained conversation transcript attachment `Вставленный текст(7).txt` (735 lines), cross-checked against the current AAPS-MI-010 and AAPS-MCR-REC-001 records.

## 1. Why this ledger exists

The original full Master Cycle Registry and complete cycle specification documents have not been located in the connected repository sources inspected so far. The retained conversation transcript nevertheless contains explicit historical status statements and architectural boundaries.

This ledger preserves those statements as **CHAT-RECOVERED** evidence. It does not convert them into canonical specifications, infer missing fields, or claim that the transcript is the original registry.

## 2. Recovered cycle status statements

The transcript explicitly reports the following status snapshot under “Что восстановлено”:

| Cycle | Name as stated in transcript | Recovered status | Evidence qualification |
|---|---|---|---|
| C12 | Composition | ACCEPTED / LOCKED | Explicit status statement in retained transcript |
| C13 | Camera | ACCEPTED / LOCKED | Explicit status statement in retained transcript |
| C14 | Storyboard & Animatic | ACCEPTED | Explicit status statement in retained transcript |
| C16 | Visual Generation | ACCEPTED / LOCKED | Explicit status statement in retained transcript |
| C17 | Visual Bible | ACCEPTED | Explicit status statement in retained transcript |
| I74 | Character Identity | ACCEPTED / LOCKED | Explicit status statement in retained transcript |
| I75 | Style Identity | ACCEPTED / LOCKED | Explicit status statement in retained transcript |
| F28 | Layout & Blocking | REGISTERED (по предыдущей записи) | Explicitly qualified as based on a previous record, not independently verified |
| F29 | Character Animation | Next proposed cycle | Explicitly described as a proposed successor, not accepted |

**Important:** these are recovered historical status claims, not proof of the current canonical status. No cycle is promoted by this document.

## 3. Recovered responsibility boundaries

The retained transcript records the following separation of concerns:

| Domain | Recovered boundary |
|---|---|
| WM-012 / WLD-023 | WM-012 is the world-model foundation; WLD-023 is its extension, not a competing world-management system |
| I74 / CI-021 | I74 owns visual identity; CI-021 concerns psychology and personality |
| ACT-020 / MO-013 / CA-019 / FE-014 | Distinct concerns recorded as intention/behavior, motion, rigging and facial expression respectively |
| C14 / AU-015 / ED-016 | C14 is temporal staging; AU-015 is audio; ED-016 is editing |
| RI-017 / PROD-024 | Rendering intelligence and cross-production orchestration are separate concerns |
| Quality Intelligence | Do not create a competing standalone quality engine before mapping existing quality mechanisms |

These are recovered boundary statements. They do **not** establish a complete dependency graph, producer/consumer contract, or canonical ownership schema.

## 4. Recovered mechanism-first directive

The transcript records an explicit owner correction: a substantial part of the mechanism already exists in the account's “устройство коммуникатор человека”; do not reinvent it, and reuse what can be reused.

The follow-up discussion identifies the relevant system as SINGULYAR and records the following principles:

- **Reuse before build:** search the existing ecosystem before creating a new mechanism.
- **Adapt before duplicate:** extend or wrap a suitable existing mechanism rather than create a parallel implementation.
- **One source of truth:** avoid divergent implementations of shared mechanisms.
- **Gap-driven development:** create new mechanisms only for demonstrated gaps.
- **Provenance:** record what was reused, adapted and changed.

The transcript also records candidate SINGULYAR mechanisms and concepts: Human-first capabilities/preferences, multiple representations for one meaning, communication channels and fallback routes, information transfer, human connection/intent/state/history, P2P rooms, contracts for rights/states/objects/representations/events/evidence, and DAG/policy-gate control. It explicitly warns that not every candidate is complete; prototype sections must not be treated as production-ready.

This is an architectural reuse directive and a list of candidates, not an authorization to integrate every listed mechanism.

## 5. Recovered AAPS design intent

The transcript describes AAPS as an intelligent production center that composes existing capabilities rather than duplicating them. It names GENESIS, SINGULYAR, POLYMATH OS, Task Graph Engine, UniversalAgent and GENESIS v0.5 as candidate capability sources.

The transcript further records that:
- production intelligence and production execution should be separate layers;
- human approval remains necessary for canon, architecture and release;
- automated error detection and safe recovery must not grant authority to change artistic canon;
- generated or transmitted output is not automatically accepted;
- quality evidence should be mapped to existing owners rather than used to justify a competing QA engine.

These statements are preserved as recovered design intent. Current integration boundaries in AAPS-MI-010 and the existing read-only adapters remain controlling for implementation scope.

## 6. What this transcript does not recover

The transcript does not provide enough evidence to reconstruct complete canonical cycle specifications. In particular, it does not establish:

- complete per-cycle operation lists and their exact order;
- authoritative input/output schemas, field names, types or versions;
- required, optional or conditional input semantics;
- complete validation and acceptance criteria;
- all artifact IDs and lifecycle transitions;
- complete producer/consumer dependency edges;
- full I75 six-law text or complete C17 machine contract;
- canonical registry ordering, supersession history or version policy.

Do not fill these gaps from naming conventions, general animation practice, or inferred workflow logic.

## 7. Recommended recovery path

1. Preserve this ledger as a traceable recovery layer alongside REC-001; do not overwrite REC-001 or relabel either as canonical.
2. Build individual cycle dossiers from all retained conversation evidence, one cycle at a time, with exact quotations and a separate UNKNOWN section.
3. For each UNKNOWN, run a targeted source search across likely repositories, branches, filenames and artifact identifiers; record the exact search scope and negative-search limitations.
4. Reconcile recovered statements against any newly located original file by repository, path, branch/ref, commit and content hash.
5. Only after source reconciliation, define canonical machine-readable schemas and dependency edges.
6. Keep the executable AAPS DAG and production authorization blocked until artifact contracts, owners, validation and human approval semantics are evidenced and reviewed.

## 8. Decision boundary

This ledger adds no new accepted cycle, no artifact schema, no dependency edge, no duration, no signoff and no production permission. It is a provenance-preserving recovery aid only.

**Bottom line:** the retained history is sufficient to preserve the accepted-status snapshot and several important responsibility boundaries. It is not sufficient to recreate the full original MCR. The practical path forward is incremental, source-labelled recovery—not another speculative rewrite and not indefinite waiting for a single missing file.
