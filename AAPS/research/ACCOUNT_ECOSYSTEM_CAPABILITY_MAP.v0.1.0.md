# ACCOUNT ECOSYSTEM CAPABILITY MAP v0.1.0

**Status:** FIRST-PASS RESEARCH / NOT AN APPROVED RUNTIME DESIGN  
**Initiative:** INIT-GEN-001 — Emergent Production Fabric AAPS × GENESIS  
**Observed:** 2026-12-18  
**Scope:** 10 central repositories inspected at source/architecture level from a 91-repository account inventory. This is not a full audit of all 91 repositories and does not claim that every observed component is deployed or production-ready.

## 1. Architectural conclusion

The account already contains useful but differently mature capabilities. The correct move is not to clone them into GENESIS or force them into one universal pipeline. AAPS should expose versioned capability adapters, discover available implementations per production objective, generate alternative routes, and compare them using evidence, cost, risk, reversibility, and outcome quality.

The account currently contains components and prototypes, not one proven end-to-end multi-agent production runtime. In particular:
- a role label or a list of agents does not prove independent agents;
- a documented architecture marked PROPOSED does not prove deployment;
- a passing unit suite does not prove live production use;
- an available media backend does not prove character animation or interactive scene capability;
- the account Pentad ledger is currently TAMPERED and must not be treated as a trusted evidence authority until reconciled.

## 2. Repository capability inventory

| Repository | Observed responsibility | Evidence from source | Maturity / boundary | AAPS use |
|---|---|---|---|---|
| genesis-v05 | Creative-production research/runtime, WTIE, PPIE/ACIE proposals, AAPS integration | [PR #104](https://github.com/rtynbirf/genesis-v05/pull/104), WTIE and production modules | Integration branch CI passes; proposals remain unapproved; real scene not yet produced | Primary production domain and evidence owner |
| polymath-os | Agent identity, capability cards, AgentMesh routing, decree enforcement | runtime/src/agent_mesh.py, agent_card.py, decree_log.py, tests and JSON-RPC server | AgentMesh implementation/tests observed; broader architecture docs explicitly PROPOSED. Enforcement is optional if constructed without a DecreeLog; HTTP server defaults to localhost but emits wildcard CORS and has no auth check observed | Policy-gated capability routing; require DecreeLog, capability allowlists, and scoped decrees |
| polymath-multiagent | Async fan-out orchestration | polymath/orchestrator.py, polymath/agent.py, orchestrator tests | Prototype primitive: async fan-out and finding deduplication; no demonstrated provider isolation, budget accounting, durable provenance, timeout/retry policy, or independent reviewer | Candidate parallel executor, not the complete AAPS multi-agent fabric |
| polymat-hive | GitHub Actions crew: triage, doctor, digest, message audit | triage-agent.yml, doctor-agent.yml, digest-agent.yml, scripts/audit_agent_message.py | Workflow automation and audit helpers; not a general creative/code execution runtime | Scheduled review, triage, monitoring, evidence checks |
| commons | Canonical account TaskGraph package and scheduling math | [ADR-0018](https://github.com/rtynbirf/commons/blob/main/docs/adr/ADR-0018-taskgraph-propagator.md), taskgraph/graph.py, schedule.py, SPEC-0011 | Stdlib DAG/scheduling body; ADR says live PLAN/MCP integration is a separate step and not yet demonstrated | First candidate for DAG route scheduling |
| task-graph-propagator | Standalone semiring graph-propagation kernel | [README](https://github.com/rtynbirf/task-graph-propagator), propagator_engine.py, property tests | Research/reference implementation with deterministic property tests; Commons ADR describes the integrated TaskGraph body as its expanded form | Alternative planner/benchmark; do not duplicate blindly |
| global-practice-atlas | Curated practice passports and semantic relation atlas | АТЛАС-МЕХАНИЗМ.md, qa_atlas.py, Relomat data | Knowledge/research source, not a universal standard or automatic proof of practice quality | Discovery of candidate practices, duplicates, complements, and upstream references |
| polymath-gen | Media task orchestration and image/video backends | core/orchestrator.py, planner/critic, backends/registry.py, zai_video.py, ffmpeg_video.py | Image/video generation adapters exist; Z.AI backend requires external CLI/provider; FFmpeg assembles prepared keyframes. No inspected proof of a complete character-rig/interaction engine | Media capability adapter; use only after backend availability, provenance, URL validation, and output QA |
| singulyar | User-facing product surface and entry doors | [index.html](https://github.com/rtynbirf/singulyar/blob/main/index.html) | Offline-first/local-resource front door, CSP connect-src 'self', accessibility preferences; child door «А ПОЧЕМУ?» ·777. Runtime readiness of all doors not verified | Product interface and real acceptance environment, not the production planner |
| polimat-hub | Account governance, audit, handoff, Pentad observation ledger | [R-018 / PR #152](https://github.com/rtynbirf/polimat-hub/pull/152) | Main Pentad chain is TAMPERED at physical entry 40; fail-closed protection is proposed in draft PR #152, not active on main | Governance and audit only; do not trust current Pentad chain until repaired |

## 3. Evidence and confidence semantics

Every capability claim in this map is deliberately scoped:

- SOURCE_OBSERVED — code, schema, tests, or documentation were read in the repository.
- CI_VERIFIED — the exact referenced CI run passed for the exact commit.
- LIVE_VERIFIED — a real deployed/runtime invocation was observed.
- PROPOSED — described in a document but not established as implemented.
- UNKNOWN — not inspected or not proven.

This session's repository inspection establishes mostly SOURCE_OBSERVED. It does not establish LIVE_VERIFIED for the external runtimes above. The GENESIS PR's CI status is separately documented in the PR and handoff.

## 4. Proposed AAPS integration topology

~~~mermaid
flowchart TD
    G[Goal + desired outcome] --> R[AAPS route generator]
    R --> C[Capability registry]
    C --> TG[Commons TaskGraph adapter]
    C --> TP[Task Graph Propagator adapter]
    C --> AM[Polymath OS AgentMesh adapter]
    C --> MG[Polymath Gen media adapter]
    C --> AT[Global Practice Atlas research adapter]
    C --> HV[Polymat Hive workflow adapter]
    TG --> E[Alternative route candidates]
    TP --> E
    AM --> E
    MG --> E
    AT --> E
    HV --> E
    E --> V[Independent validation + evidence comparison]
    V --> D[Human decision / authorized gate]
    D --> X[GENESIS execution graph]
    X --> W[WTIE evidence + artifact provenance]
    W --> F[Feedback, replan, or preserve parallel route]
    F --> R
    S[Singulyar product surface] -. acceptance environment .-> X
    H[polimat-hub governance] -. audit only; Pentad currently TAMPERED .-> W
~~~

The topology is a capability graph, not a mandatory chronological pipeline. A route may use one planner, several planners in parallel, a media backend, or none of them. AAPS must preserve alternatives and record why a route was selected or rejected.

## 5. Emergent route-selection algorithm — proposal

1. **Intent normalization:** turn the approved production objective into typed outcomes, constraints, guardrails, and evidence requirements.
2. **Capability discovery:** query a versioned registry; each adapter reports capability, version, availability, cost model, data boundary, reversibility, and proof level.
3. **Parallel route generation:** ask multiple planners for candidate task graphs. Start with Commons TaskGraph and Task Graph Propagator as distinct candidates; do not assume they are equivalent until benchmarked on the same fixtures.
4. **Route normalization:** map candidate graphs into a common AAPS task/artifact/event contract without erasing their native semantics.
5. **Multi-objective comparison:** evaluate expected quality, time, cost, risk, uncertainty, reversibility, evidence coverage, accessibility, and resource constraints. Preserve Pareto alternatives instead of collapsing prematurely to one score.
6. **Policy gate:** route external or privileged operations through AgentMesh with a non-null DecreeLog, explicit AgentCards, least-privilege capabilities, and scoped decrees. A missing policy authority means fail closed.
7. **Execution isolation:** each executor receives only its task contract, artifact scope, budget, and allowed tools. A worker cannot approve its own output.
8. **Independent validation:** use separate test/evidence review, compare artifacts to acceptance criteria, and preserve disagreements as findings.
9. **Human decision:** only an authorized human approves irreversible, child-research, rights/licensing, or production-release decisions.
10. **Feedback/replanning:** observed results update route estimates; the system may branch, combine, roll back, or retain several routes.

## 6. Critical integration risks

### 6.1 Multi-agent independence
The current polymath-multiagent source demonstrates async fan-out, not independently governed model instances. AAPS must not call role labels “independent agents” unless there are separate execution contexts, identities, budgets, provenance, and independent review. This ChatGPT session itself is one model coordinating repository tools; it is not evidence of multiple independent model agents.

### 6.2 AgentMesh policy must be present
The AgentMesh tests explicitly cover a mode with DecreeLog=None, where requests are forwarded without decree enforcement. AAPS integration must require a DecreeLog and must not instantiate a permissive mesh for production operations. The scope override mechanism is decree-gated; preserve that condition. AgentMeshServer defaults to localhost, but currently emits Access-Control-Allow-Origin: * and no request authentication check was observed. Keep it loopback-only; do not expose through a proxy/tunnel or network interface until authentication, origin allowlisting, and transport security are implemented and tested.

### 6.3 Media generation is not scene production
polymath-gen exposes image/video backends, but the inspected code does not establish a complete character rig, animation state machine, collision/interaction system, or deterministic scene replay. zai-video depends on an external CLI/provider and downloads a URL returned by that provider; validate scheme/host, response size, and content before accepting it. ffmpeg assembles prepared keyframes. The acceptance scene requires a separate scene/character/interaction contract and verifiable outputs.

### 6.4 Graph engine selection
Commons ADR-0018 says the TaskGraph body is integrated into Commons but live PLAN/MCP usage remains a separate step. The standalone propagator and Commons implementation should be benchmarked side by side before AAPS adopts either as the only route engine.

### 6.5 Trust and evidence
The current polimat-hub Pentad chain is TAMPERED. WTIE/GENESIS evidence remains separately validated, but AAPS must not treat the account Pentad ledger as a trusted source until a branch-aware repair is reviewed and authorized.

### 6.6 Atlas is a research source, not a standard
Global Practice Atlas can discover methods and relations, but each candidate still needs provenance, recency, applicability, limitations, and a local test. Atlas membership is not automatic approval.

## 7. Immediate implementation order

1. Keep PR #104 draft until its architecture and human-review boundaries are accepted.
2. Complete PPIE/ACIE human review and real audience-research authorization; do not convert hypotheses into observations.
3. Review DACE/position 4 in the original production list, including its already-existing code and tests, without treating prior parallel commits as accepted.
4. Build the AAPS capability registry and adapter contracts from this map; begin read-only discovery first.
5. Benchmark Commons TaskGraph and Task Graph Propagator on identical production fixtures.
6. Add a real media/scene adapter with deterministic artifact capture and validation.
7. Produce the first controlled animated scene with characters and interaction; only that run can establish production capability.

## 8. Audit boundary

This is a first-pass capability map for the 10 central repositories above. The account inventory contains 91 repositories; the remaining repositories have not been deeply inspected in this session. Do not infer their capabilities from names, role labels, or README badges. Expand the map only with source-backed evidence and explicit maturity labels.
