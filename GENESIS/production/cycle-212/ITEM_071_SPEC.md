# GEN-PROD-071 — Определение начала, развития, кульминации и завершения.

- Source: `SOURCE_ITEMS_001_1585.md`, item 71; exact title retained.
- Owner WP01; Stage 4 (items 70–98); CORE; P0.
- Dependency: candidate story spine from item 70. This consumer never upgrades item 70's acceptance status.

## Purpose / trigger
Compile an explicit four-phase arc with beat membership, duration allocation, phase objectives, entry/exit conditions and causal transition rationale. Trigger: a versioned item-70 candidate exists.

## Typed input
`project_id`, `story_structure_ref`, `story_structure_sha256`, positive `target_duration_seconds`, `prepared_by`, `prepared_on`, `beats`, `phase_notes`, `human_review`.
Beat: unique `beat_id`, phase, strictly increasing order, positive duration, tension_score 1–10, dramatic_function, causal_link, evidence_refs.
Each phase note: objective, entry_condition, exit_condition, transition_rationale, evidence_refs. Resolution additionally requires closure: resolved | deliberately_open.

## Deterministic rules
Phases must occur exactly in order beginning → development → climax → resolution, each nonempty and contiguous. Calculate per-phase beat IDs and durations; reject over-allocation; warn on unallocated runtime. A climax below the maximum tension score is an editorial warning, not a universal aesthetic failure. No auto-writing or auto-correction.

## Dependencies / operations
Consumes item-70 ref and SHA-256. Stdlib-only pure function, idempotent, no external side effects. Validation retry budget 0; upstream authoring retry budget 2, then BLOCKED_WITH_EVIDENCE.

## Human approval / status
not_reviewed | revise | approved; approval requires reviewer_id, decision_ref, reviewed_at. Missing approval => HUMAN_APPROVAL_REQUIRED. This unit never sets ACCEPTED; independent QA and authorized production approval remain required.

## Recovery / acceptance
Field-specific errors identify bad input. Correct authored data and rerun. Tests cover order, phase continuity, evidence, durations, tension, closure, approval and hash determinism.
