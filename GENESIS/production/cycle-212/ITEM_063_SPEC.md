# GEN-PROD-063 — Проверка драматургического потенциала

## Source
GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md:63

## Purpose
Проверить, способен ли каждый вариант концепции поддерживать полноценное драматическое развитие: активный конфликт, цель героя, противодействие, ставки, эскалацию, изменение персонажа и убедительное разрешение. Результат помогает находить слабые места и рычаги доработки; не выбирает концепцию.

## Dependencies
- Required: complete GEN-PROD-060 Concept Variants Package with recomputed variants_sha256.
- Independent of GEN-PROD-061 and GEN-PROD-062: all three checks can be prepared in parallel from the same unselected concept set.
- Does not require a selected concept; selection is a later human gate in GEN-PROD-067.

## Assessment dimensions
Six evaluator-supplied dimensions (0–5):
1. Conflict definition and active opposition.
2. Protagonist agency: goal, decisions and causal influence.
3. Stakes and consequences.
4. Escalation capacity and renewed pressure.
5. Character change under conflict.
6. Resolution potential and thematic payoff.

Every score requires rationale, confidence, limitations and criterion-specific evidence. Evidence types are CONCEPT_MATERIAL, CONFLICT_ANALYSIS, STORY_STRUCTURE, CHARACTER_ANALYSIS and THEME_ANALYSIS.

## Outputs
- One Dramatic Potential Assessment per concept variant.
- Six dimension-level scores and rationales, evidence references, confidence and limitations.
- Equal-weight dramatic_potential_index_0_100 as arithmetic summary only.
- Dramatic engine explanation, failure modes, revision levers and open questions.
- Evidence register and deterministic dramatic_potential_sha256.

## Invariants
- Every upstream variant is assessed exactly once.
- Upstream GEN-PROD-060 package hash is recomputed; selected/approved packages are rejected.
- Exactly six dimensions; integer scores 0–5; criterion evidence types must resolve.
- Evaluator and independent reviewer differ.
- No ranking, winner, approval or canonical concept is generated.

## Failure and recovery
Malformed upstream package, stale hash, missing/duplicate variant assessment, invalid score, missing evidence, dangling references or absent rationale fail closed with structured findings. The compiler is pure: no input mutation and no partial writes. Correct source analysis/evidence, rerun and compare output hash.

## Acceptance
1. Valid three-variant package compiles deterministically.
2. Every variant is covered exactly once.
3. All six criteria and evidence-kind requirements are enforced.
4. Invalid/missing data and tampered upstream package are rejected.
5. Weighted arithmetic is reproducible and no automatic selection/approval occurs.
6. Contract tests pass on the submitted SHA and evidence binds exact artifacts.
7. Independent dramaturgical review accepts the result before ACCEPTED.

## Human gate and limitations
Scores are supplied by a dramaturg/evaluator and challenged by an independent reviewer. The compiler does not generate scenes, prove causality, certify a plot, predict audience response or replace a screenplay/treatment review. A high score is not a quality certificate.
