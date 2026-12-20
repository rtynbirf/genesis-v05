# GEN-PROD-062 — Проверка соответствия аудитории

## Source
GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md:62

## Purpose
Сопоставить каждую концепцию GEN-PROD-060 с реально объявленным профилем аудитории GEN-PROD-003. Оценка строится отдельно для основного и каждого вторичного сегмента. Результат — матрица соответствия и список необходимых адаптаций, а не автоматическое одобрение концепции.

## Dependencies
- GEN-PROD-060 Concept Variants Package: full schema and recomputed variants_sha256 required.
- GEN-PROD-003 Audience Decision Record: status READY_FOR_APPROVAL or LOCKED; primary audience required; secondary audiences are evaluated independently.
- If the audience record has NEEDS_INPUT, NEEDS_REVIEW, unresolved follow-ups or warnings, fail closed. A READY_FOR_APPROVAL profile produces a provisional result; LOCKED still requires independent review of the fit assessment.

## Audience dimensions
Six evaluator-supplied dimensions (0–5): needs alignment, interests alignment, viewing-context fit, accessibility fit, prior-knowledge fit, representation and inclusion. Every score requires a rationale, evidence references, confidence and limitations. Each dimension has required evidence types:
- needs/interests/viewing/prior knowledge: AUDIENCE_PROFILE + CONCEPT_MATERIAL;
- accessibility: AUDIENCE_PROFILE + ACCESSIBILITY_REVIEW;
- representation/inclusion: AUDIENCE_PROFILE + REPRESENTATION_REVIEW.

Age suitability is deliberately excluded: it belongs to GEN-PROD-004 and must not be inferred or duplicated here.

## Matrix contract
Exactly one assessment per (concept variant × audience segment) pair. Segment keys are stable within the supplied Audience Decision Record: PRIMARY, SECONDARY-001, SECONDARY-002, etc. Each row records scores, risks, recommendations, adaptations and unresolved questions.

## Outputs
- Audience Fit Package with a complete concept × segment matrix.
- Fit index 0–100 per pair, calculated as the equal-weight arithmetic mean of six evaluator-supplied 0–5 scores.
- Source hashes for the concept package and audience decision, evidence register, human review questions and deterministic audience_fit_sha256.
- READY_FOR_APPROVAL audience profile yields PROVISIONAL_AUDIENCE_PROFILE; LOCKED yields DRAFT_FOR_INDEPENDENT_REVIEW. The output itself always remains NOT_APPROVED and NOT_SELECTED.

## Invariants
- The upstream concept package hash is recomputed; selected/approved concept packages are not accepted as candidate inputs.
- The Audience Decision Record is GEN-PROD-003 and retains requires_human_approval=true.
- One primary segment and all declared secondary segments are represented exactly once for every variant.
- All evidence references resolve; evidence kinds are criterion-specific.
- Scores are integers 0–5; confidence and limitations are explicit.
- Evaluator and independent reviewer differ.
- No ranking, winner, audience-success prediction, or automatic approval is produced.

## Failure and recovery
Malformed upstream contracts, unready audience profiles, stale hashes, incomplete concept × segment matrices, invalid scores, missing evidence or dangling references fail closed with structured findings. The compiler is pure and does not mutate input or write partial outputs. Correct the upstream profile or evidence, rerun, and compare the output hash. Do not invent audience research or silently drop a segment.

## Acceptance
1. Valid GEN-PROD-060 and GEN-PROD-003 records compile deterministically.
2. Every variant × segment pair is covered exactly once.
3. All six criteria and their evidence-kind requirements are enforced.
4. Missing/invalid audience data, evidence, scores and approvals are rejected.
5. The age-group boundary with GEN-PROD-004 is preserved.
6. Unit/contract tests pass on the submitted SHA and evidence binds exact artifact hashes.
7. Independent QA accepts the result before the item is counted ACCEPTED.

## Human gate and limitations
The evaluator supplies judgments; an independent reviewer challenges them. Audience profile approval remains owned by GEN-PROD-003. The compiler does not conduct surveys, test screenings, demographic inference, legal review, accessibility certification or market forecasting. Synthetic evidence is illustrative only.
