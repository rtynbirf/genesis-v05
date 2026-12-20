# GEN-PROD-072 — Определение драматургического конфликта

- Source: `SOURCE_ITEMS_001_1585.md`, item 72; exact source title retained.
- WP01; Stage 4 (items 70–98); CORE; P0.
- Upstream: item 71 four-phase arc (PR #221, currently not merged). Consume its immutable artifact reference and SHA-256 when integrated; do not treat an open PR as an accepted dependency.

## Outcome
A traceable conflict model expressing the protagonist's goal, opposing force, meaningful stakes, concrete obstacle, incompatibility, escalation, central dramatic question and resolution condition, aligned to all four arc phases.

## Typed input
Required fields: project_id, story_arc_ref, story_arc_sha256, central_question, protagonist, goal, opposing_force, stakes, obstacle, incompatibility, escalation, resolution_condition, conflict_type, phase_alignment, evidence_refs, prepared_by, prepared_on, human_review.
Protagonist: entity_id, description, want, need.
Conflict types: internal, interpersonal, social, environmental, technological, moral, institutional, other.
Each phase alignment (beginning/development/climax/resolution): conflict_state, change_from_previous, evidence_refs.
Optional resolution_mode: win, lose, compromise, transform, endure, deliberately_unresolved.

## Algorithm and validation
Pure deterministic compiler. Validate required text, SHA-256 lineage, protagonist fields, allowed conflict type, evidence, phase coverage, distinct goal/opposing force and meaningful stakes. Preserve authored language; never invent motivations or automatically rewrite conflict. Compute canonical output hash. Missing resolution mode and requested revision are warnings.

## Dependencies / side effects / retries
No network, filesystem writes or mutation. Idempotent for identical input. Upstream story-arc authoring retry budget: 2; validation retry budget: 0; malformed evidence blocks with field-specific errors pending correction.

## Human approval / status
not_reviewed | revise | approved. Approval requires reviewer_id, decision_ref, reviewed_at. Missing approval => HUMAN_APPROVAL_REQUIRED. This unit never sets ACCEPTED; producer authorization and independent QA remain separate gates.

## Acceptance tests
Positive complete model, lineage digest, phase-by-phase evidence, malformed fields, conflict-type enum, missing stakes, identical forces, approval provenance and deterministic output hash.
