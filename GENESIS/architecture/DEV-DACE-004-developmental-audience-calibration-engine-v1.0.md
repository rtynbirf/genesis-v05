# GENESIS — Developmental Audience Calibration Engine (DACE) v1.0

- Source: ПРОИЗВОДСТВО.txt, Part I / Stage 1 / Item 4: "Определение возрастной группы зрителей."
- Stable ID: DEV-DACE-004
- Status: DESIGNED + IMPLEMENTED; CI verification pending
- Branch: docs/aaps-mi-016-production-critique-20261218

## 1. Scope and boundary

DACE determines the intended age range(s) for a work and translates developmental evidence into content-design constraints and validation questions. It does not assume that chronological age predicts every child's abilities. It does not re-do audience segmentation (item 3), choose platform (item 5), format (item 6), genre (item 7), emotional goal (item 10), or detailed educational objectives (item 11).

## 2. Research synthesis

Sources consulted:
- American Academy of Pediatrics, "Digital Ecosystems, Children, and Adolescents: Technical Report" (2026): development is continuous; media effects and needs depend on developmental period, individual characteristics, content and context.
- AAP, "Media and Young Minds" / "Children and Adolescents and Digital Media": younger children can have difficulty transferring screen representations into real-world understanding; adult interaction and content design can scaffold learning; age alone is not the whole explanation.
- Ofcom, Children's Media Lives (2026): longitudinal qualitative research follows children over time and complements quantitative surveys; context and individual media experience matter.
- Linebarger et al./Developmental Review, "From blooming, buzzing confusion to media literacy": screen comprehension develops over time; young children may identify objects before they can integrate edits and understand full narratives. The cited review is useful background, not a universal age-cutoff table.
- Media Literacy and Early Childhood report: developmental media-literacy discussion uses age bands as practical groupings, not deterministic diagnoses.

Adopted principles:
1. Age bands are production hypotheses and labeling tools, not claims about every child.
2. Select the intended age range from the work's purpose, audience evidence, complexity and safeguarding requirements—not from a convenient marketing category.
3. Record lower and upper intended ages, rationale and confidence; allow overlapping ranges and secondary bands when justified.
4. Assess developmental dimensions separately: language, narrative comprehension, attention/load tolerance, memory/working-memory demand, symbolic/abstract reasoning, socio-emotional interpretation, sensory intensity and autonomy.
5. Distinguish chronological age, developmental variability, prior knowledge, language proficiency, accessibility needs and viewing context.
6. Do not diagnose or infer an individual child's developmental status from age or media behavior.
7. Do not claim that a child "cannot understand" something solely because of age; specify the tested task and observed evidence.
8. For younger viewers, investigate the role of caregiver co-viewing and transfer from screen to real-world experience; do not assume co-viewing is always present.
9. Age suitability is multi-dimensional: themes, fear/threat, violence, language, sensory intensity, pace, complexity, imitation risks and advertising/commercial pressure require separate review.
10. Use age-appropriate testing with informed guardian consent, child assent where appropriate, data minimization and safeguarding.
11. Pilot comprehension and emotional response with real representative viewers; synthetic panels can expose questions but cannot certify suitability.
12. Reassess after script, animatic and rough cut because content changes can alter suitability.

## 3. Developmental profile model

Each target band includes:
- band_id, min_age_months, max_age_months (inclusive, configurable; no hardcoded universal bands)
- intended_role (PRIMARY / SECONDARY)
- rationale, confidence (HIGH / MEDIUM / LOW / UNKNOWN)
- developmental_dimensions: language, narrative, attention_load, memory_load, symbolic_reasoning, socio_emotional, sensory, autonomy
- content_suitability: themes, fear_threat, violence, language, sensory_intensity, pace, complexity, imitation_risk, commercial_pressure
- viewing_assumption (independent / co_viewing / either / unknown)
- caregiver_scaffolding (required / recommended / not_assumed / unknown)
- evidence_refs, evidence_type, sample_limitations, unknowns
- review_points (script / storyboard / animatic / rough_cut / release)

## 4. Engine algorithm

1. Load approved purpose charter and audience context profile.
2. Extract explicit intended age claims from the project brief; do not infer missing ages.
3. Create candidate age ranges and document why each range is being considered.
4. For each range, assess relevant developmental dimensions individually; do not collapse into one "maturity score".
5. Map narrative, language, visual density, pace, sensory intensity and thematic content to the dimensions they demand.
6. Identify potential mismatches and accommodations, including caregiver scaffolding where relevant.
7. Run content suitability and safeguarding review separately from comprehension review.
8. Classify each claim as observed / sourced / hypothesis / unknown and attach provenance.
9. Design age-appropriate prototype tests at storyboard/animatic/rough-cut stages.
10. Require real audience evidence for approval; synthetic personas are advisory only.
11. Produce recommended intended range(s), uncertainty, limitations and required design constraints.
12. Human approver accepts, revises or rejects the age range; preserve the decision record.
13. Re-evaluate whenever script, edit, intensity, dialogue or educational complexity changes.

## 5. Acceptance criteria

- At least one intended age band is explicitly proposed; no age is silently inferred.
- Range rationale and confidence are recorded.
- Developmental dimensions are considered separately; no single maturity score substitutes for analysis.
- Suitability review covers themes, fear/threat, violence, language, sensory intensity, pace, complexity and imitation risks.
- Chronological age is not treated as an individual diagnosis or guarantee of ability.
- Evidence provenance and sample limitations are visible.
- Co-viewing/caregiver support is an explicit assumption, not an invisible default.
- Child testing has consent, assent where appropriate, safeguarding and data-minimization controls.
- Synthetic-only evidence cannot approve an age band.
- Review is repeated at animatic and rough-cut stages and after material changes.
- Final approval is human and versioned.

## 6. Outputs

- Developmental Age-Band Proposal
- Developmental Demand Matrix
- Content Suitability & Safeguarding Assessment
- Viewing / Caregiver Scaffolding Assumptions
- Evidence & Uncertainty Ledger
- Age-Appropriate Test Plan
- Approval and Change-Impact Record

## 7. GENESIS integration

- Inputs: DEV-PPIE-002 Purpose Charter; DEV-ACIE-003 Audience Context Package; script/story concept when available.
- Outputs: approved age range(s), developmental demand matrix, suitability constraints and test plan.
- Interfaces: item 5 platform, item 6 distribution format, item 10 emotional impact, item 11 educational design, later script/storyboard/animatic/rough-cut gates.
- Gate: no child-facing script/animatic is approved without an age-range proposal and suitability review.
- Change: create a new version and impact analysis; preserve previous approved profile.
- Failure: unsupported age assumptions, missing safeguarding, synthetic-only validation or unresolved content risks -> NEEDS_HUMAN_REVIEW.

## 8. GENESIS project application — provisional only

The project context establishes child-facing educational/entertaining animation and adult-supported viewing as a design consideration. It does not establish a validated age band. Therefore DACE must not invent a target such as 3–5, 5–7 or 6–9. The correct age range remains OPEN until the intended content complexity and audience evidence are assessed.

## 9. Status

Initial deterministic age-band profile validator and unit tests implemented. GitHub CI must be checked separately. No claim of empirical child testing, formal age rating or production deployment.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and supplies/consumes transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer this engine's authority to ENA, silently infer its fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
