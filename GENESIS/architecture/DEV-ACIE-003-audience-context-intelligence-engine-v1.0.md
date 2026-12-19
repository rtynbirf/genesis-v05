# GENESIS — Audience Context Intelligence Engine (ACIE) v1.0

- Source: ПРОИЗВОДСТВО.txt, Part I / Stage 1 / Item 3: "Определение целевой аудитории."
- Stable ID: DEV-ACIE-003
- Status: DESIGNED + IMPLEMENTED; CI verification pending
- Branch: docs/aaps-mi-016-production-critique-20261218

## 1. Scope and boundary

ACIE defines who the work is intended to serve, using evidence about needs, motivations, content relationship, viewing context, comprehension barriers, access needs and stakeholder roles.

It does NOT set the age band (item 4), viewing platform (item 5), distribution format (item 6), genre (item 7), artistic concept (item 9), emotional target (item 10), or detailed learning objectives (item 11). These are separate decisions. ACIE can pass constraints and research questions to those items but must not silently decide them.

## 2. Research synthesis and adopted principles

Sources consulted:
- NIST Human-Centered Design / ISO 9241-210: explicit understanding of users, tasks and environments; involve people throughout; evaluate iteratively; whole experience; multidisciplinary perspectives.
- U.S. Digital.gov HCD guide: discovery before solutions; observe and interview; test assumptions; iterate; include multiple perspectives.
- OECD 2026 Public Communication Handbook: segmentation by values/identities and motivations can add insight beyond demographics; combine quantitative patterns with qualitative interviews/focus groups. Synthetic profiles can help explore hypotheses but are not real people and must not replace empirical engagement.
- OECD, Educating Our Youngest: co-viewing with caregivers can provide scaffolding through questions and explanations; benefits vary and should not be overclaimed.
- Public Media Alliance, Handbook on Radio and Television Audience Research: qualitative interviews, focus groups and observation reveal motivations; quantitative research can test prevalence but cannot substitute for depth.

Adopt:
1. Audience is not synonymous with age or demographics.
2. Segment by meaningful differences in needs, motivations, familiarity, viewing context, access barriers and relationship to the content.
3. Distinguish intended viewer, co-viewer/caregiver, purchaser/commissioner, educator and gatekeeper; do not merge them into one persona.
4. Use mixed methods when warranted: desk research, observation, interviews, focus groups, prototype tests and quantitative validation.
5. Label every claim as observed evidence, sourced evidence, hypothesis or unknown.
6. Personas are evidence summaries, not fictional stereotypes; never treat a synthetic persona as a real participant.
7. For children, use age-appropriate, ethical, guardian-consented research and minimize personal data; do not infer sensitive traits.
8. Treat co-viewing as a context to investigate, not an assumed universal behavior or guaranteed learning mechanism.
9. Include accessibility and language needs without stigmatizing or reducing people to diagnoses.
10. Audience knowledge is versioned and revisited after prototype tests and release; avoid overfitting to a tiny sample.
11. Avoid false precision: small qualitative samples generate hypotheses, not population statistics.
12. Keep business/market audience (who chooses, pays, commissions) separate from the actual viewer.

## 3. Audience profile model

Each segment includes:
- segment_id, segment_name, role (VIEWER / CO_VIEWER / CAREGIVER / EDUCATOR / PURCHASER / GATEKEEPER / OTHER)
- needs, motivations, desired experience
- content familiarity and relevant interests (only evidence-supported)
- viewing_context (alone / co-viewing / classroom / group / background / unknown; multi-valued)
- barriers (comprehension, attention/context, language, sensory/accessibility, technology, cultural relevance, unknown)
- access_requirements and language_preferences (optional, non-sensitive, purpose-limited)
- evidence_refs and evidence_strength
- confidence (HIGH / MEDIUM / LOW / UNKNOWN)
- hypotheses, unknowns, exclusions and research questions
- priority (PRIMARY / SECONDARY / OUT_OF_SCOPE)
- sample limitations and review date

Age range is deliberately excluded from decision fields and remains owned by item 4. Platform remains owned by item 5.

## 4. Engine algorithm

1. Read approved purpose charter and explicit project brief; do not invent audience facts.
2. Enumerate stakeholder roles, separating viewer from chooser, caregiver, educator and purchaser.
3. Generate candidate audience segments from explicit evidence and research questions.
4. For each segment, record needs, motivations, content relationship, context, barriers and access requirements.
5. Classify each field as observed / sourced / hypothesis / unknown; attach provenance.
6. Evaluate evidence quality, sample diversity, recency, representativeness and possible researcher bias.
7. Select research methods proportionate to uncertainty and risk: interviews/observation for discovery; prototype viewing for comprehension and experience; surveys/analytics only for questions they can validly answer.
8. Do not convert qualitative frequency into population percentages.
9. Identify primary and secondary segments; require a rationale and human approval.
10. Run inclusion, accessibility, child-safeguarding and privacy checks.
11. Output research gaps and next-best research actions; block approval when critical audience assumptions remain untested.
12. Re-test audience hypotheses against animatic/rough cut and after release; version all changes.

## 5. Acceptance criteria

- Viewer and non-viewer stakeholder roles are distinct.
- Age is not inferred or silently set by this engine.
- Every segment has needs/motivations/context/barriers or explicit UNKNOWN fields.
- Evidence provenance and confidence are recorded.
- Hypotheses are visibly distinguished from facts.
- Primary segment selection has a documented rationale.
- Qualitative findings are not presented as statistically representative.
- Synthetic personas never count as empirical audience evidence.
- Child research has guardian/ethics safeguards and data minimization.
- Accessibility and language barriers are considered.
- Critical gaps produce NEEDS_RESEARCH or NEEDS_HUMAN_REVIEW.
- All changes are versioned; approved profiles are not overwritten.

## 6. Outputs

- Audience Context Map
- Audience Segment Register
- Viewer / Stakeholder Role Map
- Evidence & Confidence Ledger
- Research Plan and Research Gap Report
- Inclusion, Accessibility & Safeguarding Checklist
- Audience Approval Record
- Post-test / Post-release Audience Learning Report

## 7. GENESIS integration

- Inputs: DEV-WTIE-001 work type profile; DEV-PPIE-002 purpose charter; project brief and sourced research.
- Outputs: approved audience profile, segment priorities, evidence gaps and research plan.
- Interfaces: item 4 age group; item 5 platform; item 6 distribution; item 10 emotional experience; item 11 educational design.
- Gate: no audience-dependent creative brief is approved while primary segment or critical assumptions remain unresolved.
- Change: create a new version and impact analysis; preserve prior approved audience profile.
- Failure: unsupported demographic assumptions, conflated viewer/chooser roles, unsafe child research, or missing provenance -> NEEDS_HUMAN_REVIEW.

## 8. GENESIS project application — provisional only

Current known design intent from the project context: child-facing educational/entertaining animation is watched with an adult who reads or supports the material; the child is not assumed to independently read dense content. This suggests at least two distinct roles to investigate:
- primary viewer: child;
- co-viewer / mediator: adult caregiver.

This is a research hypothesis, not a fully validated audience profile. Exact age band remains item 4. Interests, viewing contexts, language, access needs and segment priority require evidence and must not be invented.

## 9. Status

Initial deterministic profile validator and unit tests implemented. GitHub CI must be checked separately. No claim of production deployment or empirical audience validation.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and supplies/consumes transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer this engine's authority to ENA, silently infer its fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
