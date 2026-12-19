# GENESIS — Primary Purpose Intelligence Engine (PPIE) v1.0

- Source: Part I / Stage 1 / Item 2 of ПРОИЗВОДСТВО.txt
- Source wording: "Определение основной цели произведения."
- Stable ID: DEV-PPIE-002
- Status: DESIGNED + IMPLEMENTED (CI verification pending)
- Branch: docs/aaps-mi-016-production-critique-20261218

## 1. Scope boundary

This engine determines why the work exists and what primary change or experience it is intended to create. It does not decide the audience (item 3), age group (item 4), platform (items 5–6), genre (items 7–8), artistic concept (item 9), emotional target (item 10), or detailed educational component (item 11). Those are downstream or neighboring specifications. It may record interfaces to them, but must not silently decide them.

## 2. Research synthesis

- Elon University, Creative Brief: define strategic objectives, prioritize multiple objectives, state the central message, action, approval authority and success metrics.
- Adobe, Creative Brief: connect project purpose and objectives with audience, timing and measurable expected results.
- MIT Teaching + Learning Lab, Backward Design: identify desired results, determine acceptable evidence, then plan the learning experience.
- CDC, Design Training: Learning Objectives: learner-centered, observable, specific and measurable objectives; SMART and Bloom's taxonomy are useful for educational outcomes.
- Unity Learn, Backward Design: identify the result first, define evidence, then design the experience.

Adopted principles:
1. Separate purpose, objective, outcome, output, message, metric and evidence.
2. Allow one primary purpose and multiple secondary purposes; do not flatten them into an unordered list.
3. Express objectives as observable audience/work outcomes where feasible.
4. Preserve qualitative artistic objectives; do not force every objective into a numeric KPI.
5. Define evidence and measurement before production, then validate after release.
6. Distinguish controllable production outputs from audience outcomes influenced by external factors.
7. Record assumptions, attribution limits, risks, owner and approval.
8. Resolve goal conflicts explicitly; do not silently optimize for views or engagement.
9. For educational intent, use backward design: intended learning result → acceptable evidence → content/experience design. Detailed learning objectives belong to item 11.
10. A goal can be approved with qualitative evidence when quantification would distort the work, provided the rationale and review method are explicit.

## 3. Objective model

Each objective contains:
- objective_id, statement, priority (PRIMARY / SECONDARY / GUARDRAIL)
- intended_change (what should be different after viewing)
- level (work_output / audience_experience / audience_outcome / downstream_action)
- success_criteria (observable evidence, qualitative or quantitative)
- measurement_method, baseline, target, time_window (nullable; never fabricated)
- attribution (direct / contributory / weak / unknown)
- assumptions, risks, owner, approver, status
- linked_message (optional; not a substitute for the objective)

## 4. Engine algorithm

1. Normalize the project brief and extract only explicit purpose statements.
2. Separate why the work exists from what will be produced and how it will be distributed.
3. Generate candidate objectives and classify each by outcome level.
4. Require exactly one PRIMARY objective for approval; permit zero or more SECONDARY objectives and GUARDRAILS.
5. Convert vague objectives into observable statements without changing intent; retain the original wording.
6. Identify evidence that would demonstrate each objective.
7. Select qualitative, quantitative or mixed measurement appropriate to the objective.
8. Record baseline/target/time window only when supplied or researched and approved; otherwise mark UNKNOWN / NOT_APPLICABLE.
9. Assess attribution and external influences; do not claim causation from correlation.
10. Detect conflicts, metric gaming, vanity metrics, impossible targets and objectives outside the work's control.
11. For educational purpose, emit an interface request to item 11 for learning-objective decomposition; do not duplicate that work here.
12. Generate a Purpose Charter and decision record for human approval.
13. After release, compare evidence with intended outcomes and feed findings into the next iteration without rewriting the original approved objective.

## 5. Acceptance criteria

- Exactly one primary objective is designated before approval.
- Purpose is not confused with genre, platform, audience, deliverable or message.
- Every objective has an observable success criterion or an explicit qualitative evaluation rationale.
- Metrics have defined source, method, period and attribution limits, or are explicitly unknown.
- Vanity metrics cannot be the sole evidence of audience impact.
- Conflicts and trade-offs are surfaced for human decision.
- Original wording and all revisions remain traceable.
- Educational objectives are handed to item 11 for detailed design.
- Post-release evidence is recorded separately from pre-production assumptions.

## 6. Outputs

- Purpose Charter
- Objective Register
- Outcome & Evidence Map
- Measurement Plan
- Goal Conflict Report
- Approval / Decision Record
- Post-release Outcome Review

## 7. GENESIS integration

- Inputs: approved work-type profile (DEV-WTIE-001), project brief and explicit constraints.
- Outputs: proposed primary purpose, secondary objectives, evidence plan and approval request.
- Consumers: items 3–11, concept development, story development, production planning and release evaluation.
- Gate: no downstream creative brief is marked approved until primary purpose and evidence strategy are approved.
- Change: create a new version and impact analysis; preserve previous approved purpose.
- Failure: ambiguity, conflicting primary objectives or unsupported claims -> NEEDS_HUMAN_REVIEW.

## 8. Current project application

Provisional candidate only: create engaging educational animation that helps a child become curious about a topic and retain/understand a small number of meaningful ideas through story and visual experience, rather than relying on dense text or passive information delivery. This is not approved as the final primary objective until success evidence and scope are agreed. Do not infer metrics, age range or episode duration here.

## 9. Status

Designed and implemented as an initial deterministic validation module. CI result must be checked separately. No claim of production deployment.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and exchanges transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer authority, infer fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
