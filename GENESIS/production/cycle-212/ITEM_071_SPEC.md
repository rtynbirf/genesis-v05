# GEN-PROD-071 — Определение начала, развития, кульминации и завершения.

- Source: `SOURCE_ITEMS_001_1585.md`, item 71; exact title preserved.
- Owner: WP01; stage 4, items 70–98. Priority P0; applicability CORE.
- Depends on GEN-PROD-070 candidate story spine and approved concept package (item 69).
- Output is a phase-arc diagnostic, not an accepted story or creative approval.

## Purpose and trigger
Triggered when a candidate four-phase structure exists. Determine whether the beginning, development, climax and resolution each have a declared dramatic function and whether adjacent phases have traceable transitions.

## Input contract
Top-level: project_id, story_structure_ref, version, phases, human_review.
Exactly four phase cards: beginning, development, climax, resolution. Each requires summary, dramatic_function, entry_state, exit_state, turning_point, stakes and evidence_refs.
Climax additionally requires irreversible_choice and consequence.
Resolution additionally requires outcome, open_threads and closure_evidence_refs.
A transition is supported by exact equality of prior exit_state and next entry_state, or a supplied transition_ref. No semantic similarity is guessed.

## Deterministic decisions
- Reject missing/extra phases, missing text, malformed or absent evidence references.
- Require explicit climax choice and consequence.
- Require explicit resolution outcome, open-thread list and closure evidence.
- Emit escalation warnings for repeated turning points/stakes and verbatim climax-consequence/resolution-outcome repetition.
- Human review values: not_reviewed/revise/approved. Approved requires reviewer_id, decision_ref and reviewed_at.
- Canonical JSON SHA-256 binds output. No automatic rewriting, plot invention, network calls or file writes.

## Output and recovery
Returns source identity, ordered phases, transition diagnostics, normalized phase cards, errors/warnings, review state and output hash. Invalid data yields BLOCKED_WITH_EVIDENCE; correct the named fields and rerun. Missing approval yields HUMAN_APPROVAL_REQUIRED. Pure and idempotent; upstream authoring retry budget 2, validator itself never retries.

## Acceptance
Tests cover valid/unreviewed, approved metadata, missing/extra phases, phase-specific requirements, evidence bounds, transitions, escalation warnings, malformed review, determinism, input immutability and adversarial types.
