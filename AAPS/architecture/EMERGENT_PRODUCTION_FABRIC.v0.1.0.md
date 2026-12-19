# AAPS Emergent Production Fabric (EPF) — Architecture v0.1.0

**Status:** Proposed architecture for bounded implementation and pilot.  
**Authority:** No canonical MCR, cycle-ID, production-write, approval or release authority is created here.  
**Purpose:** Define our own production mechanism. It is not a copy of a studio pipeline, a fixed workflow template or a new linear list of departments.

## 1. Founding law: the route is generated, not prescribed

A production objective does not arrive with a universal sequence attached. The system must discover a suitable route from:
- the intended outcome and its quality definition;
- current project state and already available artifacts;
- capabilities that actually exist (existing cycles, agents, tools, services and human expertise);
- dependencies and readiness contracts;
- hard constraints, rights, safety and policy invariants;
- resources, time, cost, uncertainty and reversibility;
- evidence from prior work and bounded experiments.

The route is a temporary, inspectable graph. It can branch, merge, loop, run in parallel, pause, be replaced or be recomposed. No studio, vendor, model, format, department structure or named methodology is normative because of its reputation.

The traffic-sign principle is architectural: a preferred direction is not a roadblock. The system must preserve alternatives unless a documented invariant, legal/rights/safety constraint or explicit authorized decision excludes one.

## 2. System shape: an emergent capability graph

The architecture has cooperating capabilities, not a single central production spine.

| Capability | Responsibility | It may coordinate when… |
|---|---|---|
| Intent resolver | Turns the requested outcome into observable success conditions and boundaries | The goal, audience or acceptance meaning is ambiguous |
| Constraint/invariant interpreter | Separates hard constraints from preferences, hypotheses and negotiable trade-offs | A route may violate rights, safety, identity, platform or project constraints |
| Capability registry | Describes available cycles, tools, models, agents, people, permissions, limits and measured reliability | The planner needs to know what can actually be done |
| Route synthesizer | Builds candidate task graphs from available capabilities and artifact contracts | A new objective or changed condition requires a route |
| Alternative explorer | Creates materially different approaches and bounded experiments | There are multiple plausible ways to achieve the outcome |
| Multi-objective evaluator | Compares quality potential, feasibility, cost, latency, risk, reversibility and evidence | A route decision must be made |
| Graph scheduler | Starts dependency-ready work, allocates resources and resolves contention | Several nodes can run concurrently or compete for resources |
| Artifact/state fabric | Tracks versioned artifacts, lineage, state, consumers and change impact | Work is produced, revised, approved, superseded or handed off |
| Evidence/provenance ledger | Records inputs, sources, model/tool versions, decisions, checks, measurements and outputs | A result must be reproduced, audited or explained |
| Verification mesh | Selects appropriate checks based on risk, artifact type, profile and downstream use | A claim of readiness, approval or completion is made |
| Human authority router | Escalates decisions according to risk, ambiguity, irreversibility and assigned authority | Automation lacks authority or confidence |
| Outcome-learning controller | Compares predictions with actual results and proposes versioned policy changes | The production outcome supplies new evidence |

These are architectural capabilities, not new AAPS cycle IDs. They may be implemented by existing systems, composed from existing cycles, or remain human-operated. A capability is not duplicated merely because the graph names its function.

## 3. Multi-center coordination

The graph has no privileged universal center. Depending on the task, any of these domains may initiate or coordinate a subgraph:

- meaning, story and factual intent;
- character, style, world and visual identity;
- composition, camera and spatial readability;
- action, acting, mechanics and interaction;
- time, rhythm, sequence and editorial assembly;
- voice, dialogue, music and sound;
- assets, scenes, simulation and rendering;
- audience understanding, accessibility and experience;
- rights, consent, safety and security;
- delivery, distribution, archive and lifecycle.

A character performance task may begin from an acting problem and pull in identity, rig, camera, sound and story capabilities. A sound-first task may begin with rhythm or dialogue and later request visuals. A real-time interactive work may have no fixed editorial timeline at all. The route is selected from the actual objective, not from an inherited department chart.

## 4. Work graph and contracts

Each executable node declares:
- intent and expected result;
- required input artifacts and accepted versions;
- capability/agent/tool requirements and permission scope;
- preconditions, dependencies and readiness level;
- operation strategy and permitted alternatives;
- resource/time/cost budget and stop condition;
- output artifact contract and provenance requirements;
- machine checks, human review requirements and risk class;
- retry/recovery behavior and idempotency;
- downstream consumers and change-impact rules.

Edges are typed, not merely sequential:
- requires — input must exist in an accepted state;
- informs — useful context, not a hard dependency;
- constrains — invariant or limit;
- produces — output artifact;
- validates — evidence about an artifact or claim;
- approves — authorized decision bound to an exact version;
- supersedes — a newer artifact replaces an earlier one without erasing it;
- triggers — event causes a node or subgraph to be reconsidered;
- conflicts_with — unresolved incompatibility requiring resolution or explicit coexistence.

A graph may contain alternative branches. The system must not merge incompatible branches into a false consensus; it preserves their assumptions and evidence until a decision is justified.

## 5. Route synthesis and selection

For a request, the planner must:

1. Resolve the intended outcome and how success will be observed.
2. Load relevant project state, source positions, existing cycle contracts and artifacts.
3. Identify applicable hard constraints and separate them from preferences.
4. Discover available capabilities and their current measured readiness.
5. Generate more than one candidate route when meaningful alternatives exist.
6. Identify unknowns that could change the route; create the smallest useful experiment to reduce them.
7. Estimate quality potential, feasibility, resource demand, latency, risk, reversibility and evidence strength.
8. Present a Pareto set when no route dominates on every objective; do not hide trade-offs inside one arbitrary score.
9. Select a route under the owner's declared priorities and authority.
10. Record why alternatives were selected, deferred or excluded, and what evidence would reopen the decision.

A route can be optimal for one episode and poor for another. Reuse the capability, not the assumption that its previous route is universal.

## 6. Dynamic controls instead of a fixed gate staircase

Existing source gates G01–G16 and GENESIS G0–G7 remain intact and retain their existing owners. EPF does not replace them.

Within the graph, controls are triggered by risk and state:
- irreversible publication or rights use;
- high-impact character/style/story canon changes;
- external spend or resource commitment;
- safety, privacy, consent or legal uncertainty;
- low-confidence or unverified factual claims;
- finalization, release and archival operations;
- repeated failure or budget/latency thresholds.

A control may be a machine check, human review, dual approval, bounded prototype or a hard stop. It is attached to the relevant artifact and event, not inserted as a universal chronological stage.

Technical verification, creative approval, rights clearance and release authorization are separate evidence types. A green check never impersonates a human decision.

## 7. Artifact and state fabric

The artifact is the durable unit of work. It has a stable identity, immutable versions, content hash, provenance, dependencies, consumers and explicit state.

Minimum state vocabulary:
- PROPOSED — candidate exists, not yet validated;
- IN_PROGRESS — an authorized operation is underway;
- NEEDS_REVIEW — output exists and awaits required evaluation;
- ACCEPTED — required checks and authorized decisions are attached to this exact version;
- BLOCKED — a named condition prevents use;
- SUPERSEDED — a later version replaces it; history remains;
- REJECTED — an authorized decision rejects this candidate with rationale;
- ARCHIVED — retained under lifecycle policy.

No state transition is inferred from a file being present or a job completing. Changes create new versions; they do not overwrite approved history. When an upstream artifact changes, only affected descendants are invalidated unless evidence demonstrates broader impact.

## 8. Learning without self-deception

The system records forecast versus actual:
- quality and defect outcomes;
- iteration count and root cause;
- elapsed time, queue delay and resource cost;
- route changes and why they occurred;
- human overrides and their later outcomes;
- escaped defects, recovery success and restore results;
- confidence calibration and false-pass/false-fail rates.

Learning may propose changes to route policies, capability ratings or test coverage. It cannot silently rewrite canon, rights, authority or acceptance criteria. Every policy update is versioned, compared against a baseline and reversible.

Do not optimize only for speed, cost, number of completed tasks or visual polish. A metric becomes dangerous when it replaces the actual intended outcome.

## 9. Relationship to the 1,585 source positions

The immutable source list is preserved in PRODUCTION_INVENTORY_SOURCE_v1.txt. Its positions are normalized in production_position_registry.v0.1.0.jsonl:
- 1,560 stage operations (source positions 1–1560);
- 25 cross-cutting processes (source positions 1561–1585);
- 1,585 stable provenance IDs SRC-POS-0001 through SRC-POS-1585.

Normalization does not mean adoption. Every record begins with assessment_status=UNASSESSED, applicability=UNASSESSED, ownership=UNASSIGNED and target_domain=UNASSIGNED. No item is deleted, merged, rejected, assigned to a runtime or declared mandatory by this registry.

A source position can map to multiple capabilities; multiple source positions can inform one capability; some may remain context, optional, obsolete for a particular project or unresolved. Those decisions require provenance-linked assessment. The original wording and source line remain available.

The critique/recommendation dossier remains a separate decision-input source. A recommendation may:
- reveal a missing capability;
- expose a contradiction;
- improve an existing mechanism;
- be partially useful only in a defined context;
- be inferior to an existing AAPS/GENESIS capability;
- remain an unresolved alternative;
- be rejected by our own evidence-backed decision.

No option is silently discarded or accepted because it came from an external reviewer.

## 10. Pilot design and falsifiable acceptance

The first pilot must not merely show that a diagram or orchestrator runs. It must compare at least two materially different routes against the same production objective.

Pilot candidate: one real animated scene with character identity, intentional acting, spatial interaction, camera, sound timing and a finished reviewable output. Static cards or a storyboard alone do not satisfy the scene objective.

Record for each route:
- time to first valid result;
- number and cause of iterations;
- identity/continuity defects;
- acting, contact and timing quality;
- artifact lineage completeness;
- human review latency and intervention;
- compute/API/resource cost;
- failed operations and recovery;
- downstream rework caused by upstream changes;
- final acceptance decision and unresolved defects.

The pilot succeeds only if the selected route produces an accepted result, the evidence is reproducible, the system can explain why it selected that route, and the alternative route remains documented with its trade-offs. A single successful demonstration does not prove general superiority.

## 11. Non-goals and safeguards

- No claim that AAPS is already autonomous or deployed.
- No new cycle IDs or replacement of the Master Cycle Registry.
- No alteration of GENESIS G0–G7 or existing artifact authority.
- No universal stage order, editorial hub, software stack or studio template.
- No silent automatic adoption of the 1,585 source items or critique proposals.
- No automatic approval of creative canon, rights, safety or release.
- No optimization policy learned from unverified or selectively sampled outcomes.

## 12. Next implementation increments

1. Complete source-position registry integrity validation and regression tests.
2. Assess the 1,585 positions and every review proposal without changing the source.
3. Inventory existing GENESIS/AAPS/COMMONS capabilities and exact contracts.
4. Define the graph/artifact/evidence schemas and event semantics.
5. Build a route synthesizer that can emit multiple candidate graphs.
6. Run two competing routes through the same real animated-scene pilot.
7. Compare measured results; retain, adapt or reject components by evidence.
8. Only then authorize bounded runtime integration through owner decisions and append-only ADRs.


## 13. GENESIS becoming law — semantic alignment

GENESIS contributes a becoming-oriented semantic law to the fabric. Its five foundational dynamics are **ВОЗНИКАТЬ → РАЗЛИЧАТЬСЯ → ВЗАИМОДЕЙСТВОВАТЬ → ИЗМЕНЯТЬСЯ → ПОВТОРЯТЬСЯ**. Seven secondary operations—pattern discovery, organization, verification, generalization, transmission, reconfiguration and generation—make the consequences of those dynamics intelligible, testable and extensible.

The five dynamics are not a mandatory five-stage route, and the twelve total operators are not twelve equal primitives. They are semantic capabilities that a route may invoke, combine, repeat, parallelize or leave explicitly inapplicable. EPF remains responsible for synthesizing and recomposing candidate work graphs; GENESIS makes the intended becoming and its observable consequences explicit.

The production graph must therefore preserve both:
- **what exists now** (artifact/state references, versions and capabilities), and
- **what happened and became different** (events, causes, transitions, evidence and generated follow-up work).

The event history is append-only. A file's existence is not evidence that a transformation occurred; a started node is not a completed result. Existing approval and release authority remains unchanged.
