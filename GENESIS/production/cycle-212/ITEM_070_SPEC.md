# GEN-PROD-070 — Формирование общей структуры истории.

- Source: `SOURCE_ITEMS_001_1585.md`, item 70 (exact source title retained).
- WP owner: WP01; stage 4, items 70–98.
- Applicability: CORE. Priority: P0. Human creative ownership remains mandatory.

## Purpose and trigger
Compile a versioned story spine after concept approval and before detailed dramaturgy (items 71–98). Trigger: approved concept package is available.

## Typed input
`project_id`, `concept_id`, `concept_package_ref`, `version`, `prepared_by`, `prepared_on`, positive integer `target_duration_seconds`, four phase objects, ordered `beats`, `human_review`; optional `source_refs`.
Each phase (beginning/development/climax/resolution) has summary, dramatic_function, entry_state, exit_state, evidence_refs. Each beat has unique beat_id, phase, increasing order, title, description, dramatic_function, owner_id, duration_seconds, character_ids, evidence_refs.

## Deterministic rules
- Exactly four named phases; at least one beat in every phase.
- Beat order is strictly increasing; IDs unique; durations non-negative and total cannot exceed target runtime.
- Missing runtime allocation is a warning, not silently padded.
- Human review states: not_reviewed/revise/approved. APPROVED requires reviewer_id, decision_ref, reviewed_at.
- No creative text is generated or rewritten by this validator. Output SHA-256 is over canonical JSON.

## Dependencies and outputs
Depends on approved item 69 Concept Package. Output: validated story structure JSON with source ID/title, algorithm version, phase/beat data, warnings/errors and output hash. Pure adapter, no external side effects; idempotent. Upstream retry budget 2; validation itself does not retry or mutate input.

## Failure/recovery and acceptance
Malformed input => BLOCKED_WITH_EVIDENCE with field-specific errors. Correct source data and rerun. Human review absent => HUMAN_APPROVAL_REQUIRED. Acceptance tests cover schema, phases, ordering, durations, evidence, approval boundary, deterministic hash and adversarial inputs.

## Status boundary
This implementation can validate and compile a candidate outline. It cannot mark item ACCEPTED; independent QA and evidence tied to exact source/output hashes are required.
