# GENESIS Full Cycle — Operating Board v1.4
**Date:** 2026-12-20  
**Status:** Canonical operating rules  
**Based on:** World best practices 2025–2026 (Director+Workers architecture, front-load creative decisions, evidence-first delivery, vertical slices, AI-as-accelerator + human-for-intent)

---

## North Star
We optimize **flow of working value**, not agent utilization.  
Primary near-term KPI = number of complete **Vertical Slices** that successfully run from idea to minimal release package with full evidence chain.

---

## 1. Architecture Principle
- **INT** = sole Director / Orchestrator (owns state, queue, unlock decisions, evidence gates).
- **WP agents** = specialized Workers. They do not own shared state.
- **QA** = continuous independent verification.

---

## 2. Hard WIP Limits
Active simultaneously:
- INT (always)
- WP01 (current focus)
- maximum **one** additional WP (only after explicit INT unlock)
- QA (continuous, not counted against limit)

Any violation → stop and escalate to human.

---

## 3. Priority Sequence
1. Stabilize Stages 1–17 (green CI on exact HEAD + growing ACCEPTED set)
2. Complete WP01 hand-off through INT
3. Deliver **one full Vertical Slice** (idea → research/concept → story/script → breakdown → visual development → animatic/previs → minimal release package) with complete evidence lineage
4. Only after that unlock subsequent WPs

---

## 4. Claim Discipline (Pull system)
Before any work:

```
CLAIM: <ROLE>
Branch: <name>
Scope: exact stage / item range / vertical-slice component
Depends on: ACCEPTED upstream IDs or explicit INT unlock
Expected PR: ...
```

Competing claims on the same scope are rejected.

---

## 5. Definition of Done (binary)
A package/item is **Done** only when **all** of the following are true:

- [ ] Specification exists
- [ ] Executable implementation **or** explicit human-gate workflow
- [ ] Unit + contract tests pass
- [ ] SHA-256 evidence manifest present
- [ ] Upstream lineage preserved
- [ ] CI green on the exact HEAD containing the change
- [ ] Independent QA has accepted the result

Anything less remains in REVIEW / NEEDS_REVISION. Boilerplate is not Done.

---

## 6. Human Gates
Human approval is required only for:
- Creative intent / story / aesthetic decisions
- Legal / rights / factual verification
- Final release acceptance

All other checks should be automated + tested + QA-verified.

---

## 7. Vertical Slice Guidance
The fastest path to an industrial-capable system is not closing all 1585 items in parallel.  
It is producing 1–2 complete, evidence-backed vertical slices that prove the full pipeline works end-to-end.

Use existing `apo-chemu` pilot material as the primary candidate for the first vertical slice.

---

## 8. Safety Rails
- Never invent research, measurements, approvals or readiness claims
- Never commit generated state / secrets / temporary sidecars unless explicitly versioned
- Never auto-merge or auto-close
- Human remains final authority

---

## Current Focus
| Role  | Status     | Action |
|-------|------------|--------|
| INT   | Active     | Stabilize Stages 1–17 + enable Vertical Slice |
| WP01  | Active     | Drive items toward ACCEPTED and hand-off |
| QA    | Continuous | Verify every incoming package |
| Rest  | Waiting    | Dark until INT unlocks |

---

**This document is the canonical operating protocol.**  
Previous coordination comments are superseded by v1.4 for decision-making.
