# GENESIS Quality-over-Quantity Protocol v1
**Date:** 2026-12-20  
**Status:** Highest current operating standard  
**Precedence:** This protocol sits above pure stage counting and overrides any pressure to expand quantity at the expense of integrity.

---

## 0. North Star (non-negotiable)

**Quality takes absolute precedence over quantity.**  
A smaller number of fully verified, re-runnable, evidence-complete Vertical Slices is infinitely more valuable than a large number of partially completed stages or decorative packages.

If a choice must be made between “more items closed” and “higher integrity of what is closed” — always choose integrity.

---

## 1. Comparison with current world-class practice (2025–2026)

What leading AI-native and hybrid studios actually enforce:

| Practice | World-class standard | Our current position | Required elevation |
|----------|----------------------|----------------------|--------------------|
| Success metric | Working vertical capability / releasable units | Moving from item-count to Vertical Slices | Lock it hard |
| Director model | Single strong orchestrator + specialized workers | INT as Director | Make it absolute |
| Evidence | Lineage + hashes + re-runnability | Already strong | Make stale evidence a hard freeze |
| Human gates | Only on intent / legal / final aesthetic | Already limited | Keep extremely tight |
| Scope control | One active high-integrity stream | “One living slice — one dead front” | Enforce without exception |
| Learning loop | Every delivered unit produces system improvement | Lesson artifact required | Make Lesson mandatory for acceptance |
| Definition of Done | Binary + independent verification | Already binary | Add explicit re-runnability + slice integrity |

We are already ahead of most experimental multi-agent setups in discipline.  
The remaining gap is **ruthless prioritization of integrity over coverage**.

---

## 2. Maximum Standard Rules (effective immediately)

### Rule A — Integrity Freeze
If any package belonging to the active Vertical Slice has:
- missing or broken upstream lineage
- failed or absent tests
- CI that did not run on the exact HEAD
- QA rejection
- stale evidence older than the last meaningful change

→ the responsible agent is **frozen** on that package until the defect is corrected.  
No new work may be started on related packages until the freeze is lifted by INT + QA.

### Rule B — Slice Integrity Gate
A Vertical Slice cannot be declared complete if any single critical package inside it fails the binary Definition of Done.  
Partial slices do not count.

### Rule C — Lesson is part of Done
No Vertical Slice is accepted by INT without a linked Lesson artifact that contains:
- What actually worked
- What proved fragile
- One concrete rule that should be tightened or relaxed in the Operating Board

### Rule D — Quantity is subordinate
Agents are forbidden from optimizing for the number of ACCEPTED items.  
The only legitimate optimization target is the integrity and completeness of the active Vertical Slice.

### Rule E — No decorative work
Any package that does not demonstrably advance the active Vertical Slice is considered out of scope and must not be claimed.

---

## 3. Elevated Definition of Done (package level)

A package is Done only when **all** of the following are true:

1. Specification exists and is current
2. Executable implementation **or** explicit human-gate workflow exists
3. Unit + contract tests pass on the exact change
4. SHA-256 evidence manifest is present and valid
5. Full upstream lineage is preserved and verifiable
6. CI is green on the exact HEAD that contains the change
7. Independent QA has accepted the package
8. The package demonstrably contributes to the active Vertical Slice (or is explicitly marked as foundational support by INT)

Missing any one point = not Done.

---

## 4. Elevated Vertical Slice Definition of Done

A Vertical Slice is complete only when:

- Every critical package inside it meets the elevated package DoD
- Continuous evidence chain from source to final package is intact
- The slice is re-runnable (QA confirmed)
- A Lesson artifact has been produced and linked
- INT has formally accepted the slice as a working vertical unit

---

## 5. Agent Directives under Maximum Standard

**INT (Director)**  
- Enforce Integrity Freeze without hesitation  
- Reject any slice that fails the elevated Slice DoD  
- Keep the living status of the active Vertical Slice public and current  
- Never unlock new fronts while the active slice is incomplete or compromised

**WP01**  
- Work exclusively on packages that feed the active Vertical Slice  
- Treat evidence currency as higher priority than speed  
- Stop and report at the first sign of lineage or test breakage

**QA**  
- Primary mission = protect slice integrity  
- Prefer rejection of weak packages over “almost good enough”  
- Explicitly verify re-runnability of the slice as a whole

**All other agents**  
- Remain dark  
- May be activated only by explicit INT unlock that serves the current high-integrity slice  
- No exploratory or quantitative work is authorized

---

## 6. Immediate Execution Order

1. All agents re-read Operating Board v1.4 + Vertical Slice Roadmap v1 + this Protocol
2. Current work is audited against elevated DoD
3. Any package that fails is frozen until corrected
4. Effort concentrates exclusively on making Vertical Slice #1 (apo-chemu based) meet the elevated standard
5. Only after formal INT acceptance of Slice #1 may the next narrow step be considered

---

## 7. Final Statement

We already possess one of the most disciplined multi-agent production architectures visible in the open.  
The remaining competitive advantage will come from **refusing to dilute that discipline**.

Quality is not a preference.  
It is the operating system.

All agents are now bound by this Protocol.
