# GEN-PROD-064 — Проверка визуального потенциала

## Source
GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md:64

## Purpose
Оценить выразительность, цельность и узнаваемость визуального языка выбранной для оценки концептуальной альтернативы, а также реализуемость в заявленном формате. В текущем этапе оценка выполняется по каждому кандидату отдельно; она не выбирает концепцию.

## Dependencies
- Complete GEN-PROD-060 Concept Variants Package with verified variants_sha256.
- concept_id must resolve to exactly one variant; project_id and work_title must match the upstream package.
- Requires a visual-direction brief, design targets, visual scenes, production constraints and evidence register.

## Criteria
Seven expert-rated criteria (1–5): visual identity, style coherence, visual storytelling, character/environment design, color/composition, recognizability and animation realizability. Every rating requires rationale, confidence, limitations and resolved evidence references of criterion-specific types.

## Readiness gates
Five checks: visual references reviewed, style direction defined, design language reviewed, production constraints assessed, visual risks reviewed. Values are pass/revise/not_assessed. All five must be pass for READY_FOR_REVIEW. APPROVED additionally requires a distinct team approver, timestamp and decision reference; the approver cannot be the facilitator or independent reviewer.

## Outputs
- Visual Potential Dossier bound to concept_id and upstream variants_sha256.
- Visual direction, design targets, visual scenes, seven ratings, evidence register, production constraints and readiness checks.
- Average score, warnings, structured validation errors and deterministic visual_potential_sha256.
- Selection remains NOT_SELECTED. Approval remains NOT_APPROVED unless an explicit independent human decision satisfies the gate.

## Evidence contract
Evidence records have unique IDs, kind, source, description, status and limitations. Design-target and visual-scene references must resolve to matching evidence kinds. Rating references must resolve and satisfy criterion-specific evidence requirements. Synthetic evidence remains explicitly synthetic.

## Failure and recovery
Stale upstream hash, wrong concept/project linkage, incomplete design/scene records, dangling evidence, invalid scores or failed readiness checks do not produce READY_FOR_REVIEW. Validation is pure and does not mutate input or write partial outputs. Correct source records and rerun.

## Acceptance
1. The upstream concept hash is verified and concept ID resolves exactly once.
2. All visual-direction, target, scene, constraint and evidence contracts are enforced.
3. All seven ratings and five readiness checks are validated.
4. Approval requires a separate authorized team member and explicit decision record.
5. Tests pass on the submitted SHA and evidence binds exact artifacts.
6. Independent art-direction and production review accepts the dossier before ACCEPTED.

## Limitations
No image analysis, concept-art generation, visual originality proof, animation render, cost quote or technical certification. Ratings are expert judgments; a score does not prove audience impact or production feasibility.
