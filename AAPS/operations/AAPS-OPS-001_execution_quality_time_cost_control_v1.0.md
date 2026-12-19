# AAPS-OPS-001 — Execution Quality, Time & Cost Control

**Version:** 1.0.0  
**Status:** proposed operating standard; requires project-owner ratification  
**Scope:** AAPS research, specification, implementation, repository changes and assistant-produced work  
**Effective principle:** maximize accepted end-to-end value under explicit time, compute, review and maintenance budgets. Perfection is not an unlimited objective.

## 1. Non-negotiable execution rules

1. **Evidence before claims.** Every completion claim links to an artifact, exact Git ref/commit, test result or human sign-off. Plans, drafts, generated files and merged production behavior are distinct states.
2. **One source of truth.** Preserve existing ownership, canonical registries, accepted architectural laws and project boundaries. Never silently replace or reinterpret them.
3. **Reuse before build.** Inspect existing capabilities and owners before proposing another engine, adapter, scheduler or registry.
4. **Smallest useful increment.** Prefer a bounded, reviewable change that closes a real dependency or user-visible gap over another broad research document.
5. **No false green.** UNKNOWN, NOT_RUN, ACTION_REQUIRED, BLOCKED and NOT_APPLICABLE are not PASS. A passing test on a PR head is not evidence for main or a release.
6. **Human authority remains explicit.** Do not infer approval, canonical promotion, production enablement, release readiness or external-system consent from automated checks.
7. **Reversible by default.** Use isolated branches, explicit diffs, regression tests and rollback paths. Do not force-push, merge, alter production gates or change release manifests without authorization.
8. **Report uncertainty and discrepancies.** If sources conflict, preserve both observations, identify the exact refs and resolve before making a status claim.

## 2. Definition of Done for every work increment

An increment is DONE only when all applicable checks pass:

- **Need:** a concrete user/project outcome and the blocker it removes are stated.
- **Scope:** in-scope and explicitly out-of-scope work are stated; no scope creep.
- **Source:** relevant repository files, upstream owners and current refs were inspected.
- **Design:** interfaces, dependencies, provenance, security/rights and failure behavior are addressed where applicable.
- **Change:** the exact artifact or code change exists on a named branch/commit.
- **Verification:** relevant tests/validators run against that exact commit; results and omissions are recorded.
- **Review:** diff and regression risk are reviewed; human approval is obtained where required.
- **Handoff:** next owner/action, evidence links and remaining blockers are explicit.
- **Economics:** elapsed effort, expected benefit, ongoing cost and stop/continue decision are recorded.

If an applicable check is missing, status is PARTIAL or BLOCKED—not DONE.

## 3. Assistant self-audit (mandatory before each handoff)

Score each dimension 0–2: 0 = absent/incorrect; 1 = partial or weak evidence; 2 = fully evidenced.

| Dimension | Evidence required |
|---|---|
| Correctness & provenance | Claims match inspected source refs and exact artifacts |
| Architectural integrity | Accepted principles, ownership and safety boundaries preserved |
| Practical delivery | A usable artifact/change exists, not just advice |
| Verification | Tests/checks run on the exact proposed commit; limitations stated |
| Efficiency | Bounded scope; reuse-first; no duplicate work |
| Time/cost discipline | Value, effort, delay cost and stopping rule considered |
| Communication | Compact status, visual progress, blockers and next action |
| Accountability | Self-detected errors disclosed and corrected |

**Score interpretation:** 14–16 = ready to hand off; 10–13 = conditional, list gaps; 0–9 = do not claim completion. A critical failure in correctness, safety, provenance or approval blocks handoff regardless of total score.

## 4. Time, cost and stopping policy

For each task, define a timebox before expanding scope. At the end of the timebox:

- If acceptance criteria pass, stop and hand off.
- If a material blocker remains, report it and choose the smallest next experiment.
- If two consecutive bounded attempts produce no new evidence or reduce no risk, stop and escalate/re-scope.
- Do not polish a passing artifact unless the expected user/project value exceeds the time, compute, review and maintenance cost.
- Prioritize work by: production blocker/risk reduction; dependency unlock; user-visible value; reuse leverage; effort and maintenance burden.
- Preserve a backlog of worthwhile improvements rather than holding a deliverable indefinitely for marginal perfection.

Unknown effort is recorded as UNKNOWN, never silently estimated as zero. Estimates are ranges with assumptions, not promises.

## 5. Progress reporting contract

Report three independent progress measures; never blend them:

1. **Specification coverage:** accepted/ratified contracts and criteria completed / total known scope.
2. **Repository implementation:** changes merged to the target branch and verified / total scoped implementation items.
3. **Production capability:** end-to-end outcomes demonstrated with required human review / total defined production outcomes.

For every measure publish numerator, denominator, timestamp/ref, PASS/PARTIAL/BLOCKED/UNKNOWN counts and excluded scope. If the denominator is not baselined, show **NOT MEASURABLE** rather than inventing a percentage.

Every status update must include: completed evidence; work in progress; blockers; next bounded action; expected timebox; stop condition. PR-only work is not counted as merged implementation.

## 6. Required audit record

Each increment records:
- task ID and intended outcome;
- baseline commit and target branch;
- files/artifacts changed;
- tests and exact run IDs/commit SHA;
- review/sign-off state;
- actual effort and remaining estimate (or UNKNOWN);
- benefit/risk reduced;
- deferred improvements and reason;
- final status and next owner/action.

## 7. Initial self-assessment of the assistant

At adoption, the assistant must not retroactively claim compliance. It must audit its latest handoff against Section 3, disclose unsupported claims, and correct the repository/status record before continuing. This document itself is a proposed standard on a draft PR branch; it is not yet ratified, merged or active in production.


## 8. First assistant self-audit — 2026-12-19

**Scope assessed:** the assistant's immediately preceding status/handoff, before this policy was added, plus the corrective repository action in this same work session. This is a self-rating, not independent review.

| Dimension | Score / 2 | Evidence / gap |
|---|---:|---|
| Correctness & provenance | 1 | Re-opened repository, README and PR #45; earlier progress claims were not consistently tied to a single current ref. |
| Architectural integrity | 2 | Preserved non-canonical recovery evidence, draft PR status and production authorization boundaries. |
| Practical delivery | 2 | Added this policy and indexed it in AAPS README on the PR branch. |
| Verification | 1 | Both files were fetched back at commit `152a17980297b0bacf1f886e1611d91989b1ce3a`; no workflow run was returned for that exact new head yet. |
| Efficiency | 1 | Chose one bounded policy/index change; prior updates included unnecessary narration and repeated status discussion. |
| Time/cost discipline | 0 | No measured timebox or actual effort record was captured; cannot claim this criterion passed. |
| Communication | 1 | Corrected the report and separated known from unknown, but the prior progress view lacked stable denominators and clear independent measures. |
| Accountability | 2 | Explicitly disclosed the shortfall and recorded it rather than retroactively claiming compliance. |
| **Total** | **10 / 16** | **CONDITIONAL — not ready for an unconditional completion claim.** |

**Immediate corrective action:** use this scorecard before the next handoff; report the missing CI result as NOT_RUN until an exact-head run is visible; establish denominators before presenting percentages. The owner must ratify this operating standard before it becomes binding project policy.
