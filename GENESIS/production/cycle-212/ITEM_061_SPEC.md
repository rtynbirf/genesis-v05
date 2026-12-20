# GEN-PROD-061 — Сравнение концепций по оригинальности, выразительности, реализуемости и потенциалу

## Source
GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md:61

## Purpose
Сопоставить альтернативы GEN-PROD-060 в одном объявленном контексте. Результат — проверяемая сравнительная карта с основаниями, ограничениями, оценкой уверенности и нерешёнными вопросами. Это не автоматический выбор концепции.

## Owner / profile / priority
- Owner: WP01 (concept design / story development).
- Profile: STANDARD; CORE must retain provenance, rights, uncertainty and human decision boundaries.
- Priority: P1 after GEN-PROD-060; before audience, dramaturgy, visual and animation potential checks (062–066), selection (067), Concept Package (068) and approval (069).

## Dependencies
- Required: GEN-PROD-060 Concept Variants Package.
- The upstream package must retain selection_status=NOT_SELECTED and approval_status=NOT_APPROVED.
- This item does not approve the variants and does not unlock story development by itself.

## Inputs
1. Immutable GEN-PROD-060 package with verifiable variants_sha256.
2. Evaluation brief: target audience, format, production constraints, resource envelope, evaluation horizon and four positive weights summing to 100.
3. Evidence register: unique IDs, kind, source locator, description, evidence status and limitations.
4. One assessment per variant, with all four criterion scores, rationales, evidence references, confidence and limitations.
5. Evaluator and a different independent reviewer.

## Criteria and rubric
- **Originality:** difference from an explicitly declared comparator set. Requires comparator evidence. No finite sample proves global uniqueness or legal clearance.
- **Expressiveness:** clarity and force of the intended emotional/theme/visual promise at concept stage. Requires creative-material evidence; it is not audience validation.
- **Feasibility:** fit against the declared production context, constraints and resources. Requires production-context evidence; unknown budget, rights, schedule or technology stay UNKNOWN.
- **Potential:** plausible development/audience/story-engine horizon under stated assumptions. Requires audience-context evidence; it is not a forecast or franchise guarantee.

Each criterion uses an evaluator-assigned integer scale 0–5:
| Score | Anchor |
|---:|---|
| 0 | No usable support, or material contradiction |
| 1 | Weak support; major gaps or severe tradeoffs |
| 2 | Limited support; important unresolved weaknesses |
| 3 | Adequate within declared scope; material caveats remain |
| 4 | Strong within declared scope; manageable caveats remain |
| 5 | Exceptional relative to the declared comparator/context; not universal superiority |

Scores are signals, not facts. Confidence is recorded separately as low/medium/high. Every score requires a rationale, evidence reference and limitation.

## Outputs
- Concept Evaluation Package with a side-by-side comparison row per variant.
- Per-criterion score, declared weight, weighted points, rationale, evidence refs, confidence and limitations.
- Weighted score 0–100 as a transparent arithmetic summary only.
- Evidence register, strengths, weaknesses, risks, tradeoffs and unresolved questions.
- Deterministic evaluation_sha256.

## Invariants
- Every upstream variant is assessed exactly once; no unknown or duplicate variant IDs.
- Exactly four criteria; weights are positive and sum to 100.
- Originality uses COMPARATOR evidence; expressiveness uses CREATIVE_MATERIAL; feasibility uses PRODUCTION_CONTEXT; potential uses AUDIENCE_CONTEXT.
- Evidence IDs are unique and every reference resolves.
- The upstream package digest is recomputed before use.
- No ranking, winner, selection or approval is generated.

## Failure and recovery
- Invalid contracts, stale/tampered upstream hash, missing criterion evidence, unresolved references, invalid scores or inconsistent weights fail closed with structured findings.
- Validation and compilation are pure; they do not mutate inputs or write partial outputs.
- Correct the source record/evidence, rerun the same compiler, and compare the deterministic output hash. Do not repair by inventing evidence or changing weights after seeing a preferred result.

## Acceptance criteria
1. A valid three-variant package compiles deterministically.
2. All four criteria and evidence-kind requirements are enforced.
3. Missing, malformed, contradictory and dangling data are rejected.
4. Weights and score arithmetic are reproducible.
5. The compiler preserves uncertainty and does not select/approve a winner.
6. Unit/contract tests pass on the submitted SHA; evidence manifest records exact source and output provenance.
7. Independent review accepts the result before the item is counted ACCEPTED.

## Human gate
Evaluator supplies judgments and evidence. An independent reviewer challenges comparators, score rationales, production assumptions and uncertainty. Authorized human decision-maker chooses a concept later in GEN-PROD-067; this item cannot make that choice.

## Non-goals
No autonomous creative generation, web prior-art search, legal opinion, market forecast, audience research, production quote, or artistic-quality certification. Those require their own inputs, tools and human review.
