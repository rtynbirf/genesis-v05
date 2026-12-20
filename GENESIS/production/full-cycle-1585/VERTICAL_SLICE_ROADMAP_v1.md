# GENESIS Vertical Slice Roadmap v1
**Date:** 2026-12-20  
**Status:** Canonical execution plan for agents  
**Supersedes:** pure stage-counting progress metrics  
**Based on:** Operating Board v1.4 + emergent recommendations from best working practices 2025–2026

---

## 1. Mission Shift

We stop measuring success by the number of closed items out of 1585.  
New primary success metric:

> **Number of complete, evidence-backed Vertical Slices that successfully run from idea to a minimal releasable package.**

One working Vertical Slice is worth more than hundreds of partially described stages.

---

## 2. Core Operating Principles (must be followed by all agents)

1. **Director = INT only**  
   INT owns state, queue, unlock decisions and evidence gates. WP agents are specialized workers only.

2. **One living slice — one dead front**  
   While a Vertical Slice is in active construction, no new broad WP fronts may be opened without explicit INT unlock.

3. **Evidence is currency**  
   Without fresh, verifiable evidence (SHA-256 + upstream lineage + tests + QA), an agent has no right to continue work on that package.

4. **Front-load + focus**  
   Stages 1–17 + the first Vertical Slice have absolute priority. Everything else waits.

5. **Binary Definition of Done remains in force**  
   Package is Done only when all seven conditions are met (see Operating Board v1.4).

6. **Every completed slice produces a Lesson**  
   Mandatory short artifact: what worked, what was fragile, which rule should be tightened or relaxed.

---

## 3. Vertical Slice Definition of Done (new layer)

A Vertical Slice is considered **complete** only when **all** of the following are true:

- [ ] Continuous evidence chain exists from source item(s) to final package
- [ ] The slice can be “run” (even if the current form is animatic + temporary audio + release manifest)
- [ ] Independent QA has verified that the slice does not collapse on re-run
- [ ] At least one measurable Lesson artifact has been produced and linked
- [ ] INT has formally accepted the slice as a working vertical unit

Until these conditions are met, the slice remains “in construction”.

---

## 4. First Vertical Slice — Mandatory Focus

**Primary candidate:** material already present in `GENESIS/production/apo-chemu`  
(EP001–EP004 level content: screenplays, storyboards, science/safety cards, character material, pilot packs).

This is no longer “optional example material”.  
It is the **mandatory first Vertical Slice** that all current effort must serve.

Goal of the first slice:  
Prove that the system can take existing early-stage artifacts and drive them through a coherent evidence-backed path to a minimal releasable package.

---

## 5. Agent Work Packages under this Roadmap

### INT (Director)
- Own the Vertical Slice queue and state
- Decide which packages are unlocked for the current slice
- Enforce evidence currency and freeze agents with stale evidence
- Accept or reject completed slices
- Maintain the living “Current Slice Status” in issue #178

### WP01
- Focus exclusively on items and packages that feed the first Vertical Slice
- Drive them to ACCEPTED state with full evidence
- Prepare clean hand-off packages for INT

### QA
- Continuous verification of every package belonging to the active Vertical Slice
- Explicitly check evidence lineage and re-runnability
- Reject any package that breaks the slice integrity

### All other WP agents
- Remain in Waiting state
- May only be activated by explicit INT unlock that serves the current Vertical Slice
- No independent expansion of scope

---

## 6. Delivery Cadence

1. Stabilize Stages 1–17 sufficiently for the first slice (green CI + growing ACCEPTED set)
2. Select and lock the exact scope of Vertical Slice #1 from apo-chemu material
3. Drive the selected packages through evidence gates to a runnable minimal release package
4. Produce the mandatory Lesson artifact
5. INT formal acceptance
6. Only then consider opening the next narrow front or Vertical Slice #2

---

## 7. Reporting Format (mandatory for active agents)

In issue #178 (and own issue):

**Done** — exact packages + SHAs / PRs  
**Evidence** — lineage + tests + CI runs  
**Slice contribution** — how this moves the current Vertical Slice  
**Blockers** — with reproduction  
**Next** — one concrete next action that serves the slice

---

## 8. Relationship to Previous Documents

- This roadmap sits on top of Operating Board v1.4
- It does not cancel the 1585-item registry or stage contracts
- It changes the **priority and success metric**: vertical working capability first, full coverage second
- When in conflict, Vertical Slice focus and evidence currency take precedence over expanding the number of open stages

---

## 9. Immediate Call to Action

All agents:  
Read this document.  
Align current work to the first Vertical Slice.  
Post CLAIM only for work that directly serves it.  
Everything else stays dark until INT unlocks.

**The factory is not ready. The first working conveyor belt is the goal.**
