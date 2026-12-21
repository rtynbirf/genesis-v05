# GEN-PROD-070 — Формирование общей структуры истории.

- Source: `SOURCE_ITEMS_001_1585.md`, item 70 (exact source title retained).
- WP owner: WP01; stage 4, items 70–98.
- Applicability: CORE. Priority: P0. Human creative ownership remains mandatory.
- Algorithm: 2.0.0.

## Purpose and trigger

Compile and validate a versioned story spine after concept development and before detailed dramaturgy (items 71–98). This is a structural compiler, not an autonomous story generator.

## Structural freedom

There is **no mandatory four-act or four-phase structure**. The structure must be selected to fit the work's intent, genre, audience, tone, and narrative form.

- `structure_profile`: a descriptive label for the chosen form; it is not restricted to a closed enum.
- `structure_rationale`: why this form is appropriate for this particular story.
- `phases`: one or more named structural units, up to 24.
- `phase_order`: explicit audience-facing order of those units.
- The legacy `beginning/development/climax/resolution` profile remains accepted for backward compatibility only. It is not a universal default or acceptance criterion.
- A custom structure must provide an explicit `phase_order` and rationale.

Possible forms include (non-exhaustive): episodic, circular, nonlinear, mystery/revelation, parallel-storyline, quest, slice-of-life, observational, documentary, inquiry/discovery, musical, and hybrid forms. These are examples, not mandatory templates.

## Typed input

Required: `project_id`, `concept_id`, `concept_package_ref`, `version`, `prepared_by`, `prepared_on`, positive integer `target_duration_seconds`, `phases`, ordered `beats`, `human_review`.

Each phase has `summary`, `dramatic_function`, `entry_state`, `exit_state`, and non-empty `evidence_refs`.

Each beat has unique `beat_id`, declared `phase`, strictly increasing `order` (audience presentation order), `title`, `description`, `dramatic_function`, `owner_id`, non-negative `duration_seconds`, `character_ids`, and `evidence_refs`.

Optional beat fields:
- `story_time_order`: chronology within the story world; it may differ from audience presentation order, enabling flashbacks and parallel timelines.
- `causal_parent_beat_ids`: explicit causal dependencies. These are declarations to review, not proof of causality. The compiler does not infer causation from sequence adjacency.

## Deterministic validation

- Every phase is declared exactly once in `phase_order`.
- Every beat references a declared phase.
- Every declared phase has at least one beat.
- Beat IDs are unique; audience presentation order is strictly increasing.
- Beat durations are non-negative and cannot exceed target runtime; unallocated runtime is a warning.
- Optional story-time order must be a non-negative integer.
- Optional causal parent references must resolve to known beat IDs and cannot reference the beat itself.
- Human review states: `not_reviewed`, `revise`, `approved`. Approval requires reviewer ID, decision reference, and review timestamp.
- The four-phase legacy profile is accepted without `phase_order`; custom profiles require `phase_order` and `structure_rationale`.
- No creative text is generated or rewritten by this validator. Output SHA-256 is over canonical JSON.

## Dependencies and outputs

Depends on the concept package (item 69). Output: validated story structure JSON with source ID/title, algorithm version, selected profile, rationale, phase order, beats, warnings/errors, and output hash.

This module does not replace the three distinct narrative models described by NAR-022:
1. Story World / Event Model — what happened in the story world.
2. Plot / Causal Model — why events happen and what consequences connect them.
3. Narrative / Discourse Model — how and when the audience learns about events.

Item 070 records a proposed story spine and explicit references; it does not claim to implement a complete narrative intelligence engine.

## Failure/recovery and acceptance

Malformed or incomplete input => `BLOCKED_WITH_EVIDENCE` with field-specific errors. Correct the source data and rerun. Missing human review => `HUMAN_APPROVAL_REQUIRED`. Tests cover legacy compatibility, custom structures, phase ordering, nonlinear story-time ordering, causal reference integrity, duration accounting, evidence, approval boundary, deterministic hashing, and adversarial inputs.

## Status boundary

This implementation validates and compiles a candidate outline. It does not generate an original story, prove artistic quality, establish causality from declared edges, or mark item ACCEPTED. Independent QA and evidence tied to exact source/output hashes remain required.
