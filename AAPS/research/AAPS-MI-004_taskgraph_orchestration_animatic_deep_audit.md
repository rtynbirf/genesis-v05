# AAPS-MI-004 — Deep Audit: Task Graph, COMMONS Orchestration & Existing Creative Prototypes

**Date:** 2026-12-17  
**Status:** SOURCE-READ / CONTRACT-REVIEWED / REUSE RECOMMENDATIONS  
**No runtime tests were executed in this audit.** Test counts below are claims recorded in source specifications and reports, not tests rerun during this wave.

## 1. Executive finding

A major duplication risk has been found and resolved at the architectural level:

**COMMONS already contains an expanded task-graph propagator implementation.** The standalone `task-graph-propagator` repository is not the only donor and should not be integrated as a second AAPS scheduler. COMMONS has a package, accepted SPEC-0011, accepted ADR-0018, a test suite and a recorded live-run report.

AAPS should treat the COMMONS `taskgraph` package as the primary candidate for generic dependency-graph mathematics, subject to a read-only adapter and explicit owner approval. It is not a creative decision-maker and does not replace the AAPS Master Cycle Registry, Composition Blueprint, storyboard timeline, asset lineage, or production approvals.

## 2. Task Graph Propagator — standalone repository

Repository: `rtynbirf/task-graph-propagator`  
Inspected:
- `README.md` — SHA `3a1b53229bb62fbbe30c9c81b2e3621aeea31a57`
- `propagator_engine.py` — SHA `a8ded69c9cc124ae182a86984cb16ad0d088e939`
- `test_propagator_properties.py` — SHA `2afdef4296547028da2f1444eae3061c6da6bfcd`

The repository describes a stdlib-only Python 3.10+ graph engine built around one semiring propagator. It supports reachability, scheduling/critical path, shortest path, path counts, reliability, bottleneck analysis and cyclic fixed-point behavior. The test file documents deterministic random DAG generation (fixed seed 20261109; 160 graphs per property) and properties for idempotence, monotonicity, input-order determinism and comparison with independent BFS / path-count / Bellman-Ford oracles.

The README explicitly identifies COMMONS `taskgraph/` as the extended body of this core, including three propagation genres, pathsum, all-pairs closure and equivalence acceptance in CI. Therefore, standalone and COMMONS implementations are related, not independent candidate schedulers.

## 3. COMMONS taskgraph — strongest existing generic planning mechanism

Repository: `rtynbirf/commons`  
Inspected:
- `specs/SPEC-0011-taskgraph.md` — SHA `da515cbcdaf3a140611d5ca36c63ffeb13f6b4b8`
- `docs/adr/ADR-0018-taskgraph-propagator.md` — SHA `5410ef949adc4f6b8be5d86b20e1042fe1de8884`
- `taskgraph/sweep.py` — SHA `1155e77df4d455e27495fa24f14de6de54eebad2`
- `tests/test_taskgraph.py` — SHA `1124016db28c7e51d15c287e49245a2972fe5f02`
- `runs/2026-11-04-taskgraph/report.md` — SHA `069dade0959a4b00bf6c4646779cc59a92dbcaa8`

SPEC-0011 is marked accepted (spec-before-code), version 0.1.0, dated 2026-11-04. ADR-0018 is marked accepted. The package is explicitly a body/library rather than an organ, has no external runtime dependencies by design, and is intended to be removable without changing the COMMONS core.

### Existing capabilities documented

- One `sweep(G, phi, semiring, eps, nu)` kernel for DAG propagation.
- Semiring registry: BOOL, MAXP, MINP, COUNT, VITER, BOTT, POLY, PARETO and parameterized LOGSUM(β).
- Three equivalent execution styles on DAGs: Kahn sweep, sparse matrix/vector by Kahn layers, and incremental merge/stabilization cells.
- `pathsum` fixed-point iteration for cyclic graphs, with explicit `converged=False` on non-convergence.
- `closure` for all-pairs path aggregation.
- `makespan`, early/late propagation, slack/reserve, critical path and criticality.
- `crash_contour` for budget-constrained schedule compression, operating on a copy and recording moves.
- `free_energy` for weighted path ensembles.
- `to_dot()` and compact text reports.

### Evidence recorded in the source repository

SPEC-0011 claims acceptance for:
- 200 random plans × 4 semirings checked against brute-force path enumeration;
- equivalence of sweep and matrix styles across 200 plans × 4 semirings;
- closure equivalence on 20 plans;
- equivalence of incremental cells and Kahn sweep;
- explicit cyclic convergence/divergence handling;
- schedule, reliability, bottleneck, Pareto, path-polynomial and crash-contour reference cases.

The recorded live-run report says the suite reached 26 passed and reports 5,600 oracle comparisons with zero discrepancies. It also explicitly records that code preceded acceptance tests in that wave and names defects discovered and fixed. These are repository-reported results, not independently rerun here.

### AAPS fit

Strong fit:
- cycle dependency DAG;
- producer/consumer and artifact dependency planning;
- impact propagation after a changed artifact or contract;
- critical path and production bottleneck analysis;
- schedule / resource / reliability scenarios;
- controlled re-planning after revisions.

Not its job:
- deciding whether a composition is aesthetically good;
- deciding character identity or style compliance;
- understanding dramatic meaning or emotional performance;
- editing a storyboard or animatic timeline;
- approving generated media or overriding human gates.

**Recommendation:** AAPS should consume COMMONS taskgraph through a narrow read-only planning adapter first. It should not fork the algorithm or copy it into AAPS as a new engine. Any later execution authority must be separately authorized and constrained.

## 4. COMMONS external pipeline and orchestration

Inspected:
- `specs/SPEC-0007-pipeline.md` — SHA `ab4f991351a3ac3d2938713ba6dd90af5a33172d`
- `spikes/s3-orchestration/README.md` — SHA `f4dd0c84c14b09f78b4b4e31bfe0331182669e3b`

SPEC-0007 defines n8n as an external, not-embeddable orchestration node. Workflows are declarative JSON; commands are allowlisted; the pipeline enters the organism through explicit PID1 entry points; validation is deterministic and fail-closed; a human remains responsible for deployment, importing workflows and starting the service.

S3 compares n8n, Dify and Langflow as external/adapter/reference modes. Its README explicitly says no timing or live endpoint results should be fabricated: without configured endpoints the harness reports NO_SERVER. The inspected spike leaves its performance verdict awaiting a live machine.

**AAPS implication:** orchestration platform selection is not the first architecture decision. First define AAPS-owned contracts, event envelopes, permissions, approvals, retries and audit evidence. Then choose an external runner as a replaceable adapter. Do not embed n8n or allow an orchestration UI to bypass AAPS approval gates.

## 5. SINGULYAR composition tests — stronger evidence than the source module alone

Inspected:
- `ИНСТРУМЕНТЫ/test_composition.mjs` — SHA `879308f9e856f3abd7c89c96b9d4e8e8716a18d5`
- composition module `БИБЛИОТЕКИ/кристалл/composition.mjs` — SHA recorded in MI-003.

The test file documents tests for:
- engine identity/version and zero dependencies;
- registry validation and invalid declaration rejection;
- multiple human intents producing distinct valid manifests;
- explicit permission for microphone/recording;
- persistent memory only after explicit human choice;
- visible fallback when network capability is absent;
- honest rejection of unknown intents;
- human prohibition overriding a suggested intent composition;
- adding a new primitive without changing the engine.

This is strong evidence for the composition engine's intended semantics and test strategy. It is still communication-domain logic, not an animation composition engine.

**AAPS adaptation:** preserve capability declarations, proposed-not-command status, explicit approval, visible degradation, permission provenance and extension without core mutation. Translate the concepts into animation-specific capabilities, constraints and artifacts; do not import communication primitives or intent vocabulary.

## 6. Animatic pilot — candidate only

File: `rtynbirf/singulyar/apo-chemu/pilot-001-animatic.html`  
SHA: `6987c8c0bd2be0f3bff1de4829df72598b7d2f10`

Source inspection shows a self-contained HTML/JS educational animatic pilot with a sequence of timed shots, shot labels, narration/captions, purpose metadata, visual categories, SVG scene construction, playback clock and scrubber. It demonstrates a useful prototype for time-based shot presentation.

However, this is a single educational pilot, not yet evidence of a reusable C14 production engine. The inspected source does not establish a formal schema for shot identity, camera packages, action continuity, dialogue/sound event synchronization, revision impact, multi-track timing, or round-trip import/export.

**Recommendation:** extract its interaction and preview patterns only after defining the C14 animatic data contract. Do not promote the HTML pilot into production or assume its internal data model is canonical.

## 7. POLYMATH OS delivery pipeline

Inspected:
- `tooling/pipeline/README.md` — SHA `1b3729a6cf60aae7df9bf31bcccfa2a83e67ae19`
- `tooling/pipeline/selftest.py` — SHA `68e5a993bbe2d525f1683eb7ad261120b4478445`

The documented nine-step pipeline includes idempotent clone/repair, short-lived branch, Conventional Commits + DCO, verify gate blocking push, retry-aware push, PR/merge and fresh-clone post-push audit with checksum verification. Its self-test declares 13 offline checks covering CLI, idempotency, secrets, verify-gate behavior, DCO and empty HTTP response handling.

**Recommendation:** reuse as the repository delivery mechanism where the repository's governance and tool access permit. It must not be confused with the AAPS production scheduler or media release pipeline. AAPS media release requires its own asset approvals, provenance, rights, QC and delivery contracts.

## 8. Consolidated reuse decision matrix

| Need | Existing owner/candidate | Decision |
|---|---|---|
| Generic DAG, dependency propagation, critical path, slack, impact analysis | COMMONS `taskgraph` / SPEC-0011 | Reuse via read-only adapter; no second AAPS graph engine |
| Standalone graph implementation | `task-graph-propagator` | Treat as related upstream/core reference; compare exact API and version before any dependency |
| Composition from capabilities and explicit human choice | SINGULYAR crystal composition | Adapt pattern and contract semantics; no direct domain import |
| C14 timeline/preview interaction | SINGULYAR animatic pilot | Prototype reference only; first define canonical C14 schema |
| External workflow execution | COMMONS SPEC-0007 / n8n reference | Keep external and replaceable; AAPS owns permissions and contracts |
| GitHub repository delivery | POLYMATH OS POLIMAT_PIPELINE | Reuse for repository changes; not for creative production release |
| Capability/organ registry schema | COMMONS `organs/registry.yaml` | Schema reference only; AAPS maintains its own registry |

## 9. New architectural rules proposed for AAPS

1. **One graph authority per domain:** AAPS may maintain its own cycle/artifact registry, but generic DAG mathematics should be delegated to the existing taskgraph implementation rather than reimplemented.
2. **Planning is not execution:** taskgraph may calculate dependencies, criticality and impact; it cannot itself authorize a render, external call, irreversible edit or release.
3. **Read-only first:** initial AAPS integration receives a versioned snapshot and emits proposed plans/reports only.
4. **Human gates remain external to the graph solver:** identity/style approvals, creative acceptance, rights checks and release authorization are explicit gates with named authorities.
5. **No platform lock-in:** n8n/Dify/Langflow or another runner can be replaced without changing AAPS domain contracts.
6. **No prototype promotion by resemblance:** an HTML pilot or domain-adjacent registry is not a production engine merely because its name matches a cycle.

## 10. Next steps

1. Compare standalone `task-graph-propagator` and COMMONS `taskgraph` by API, commit lineage and semantic differences; record which is canonical and whether one is a strict superset.
2. Inspect COMMONS `taskgraph` package exports and dependency/license policy; prepare a read-only AAPS adapter proposal with pinned commit.
3. Design a minimal AAPS dependency graph model: Cycle, Artifact, Version, Producer, Consumer, Gate, Evidence and ChangeImpact. Keep it separate from creative composition and animatic timeline models.
4. Define C14 shot/timeline schema, then map the animatic pilot as a disposable UI adapter.
5. Inspect AAPS validators and identity/style contracts before proposing any execution permissions.
6. Only after these steps, run a small non-production pilot and compare planned impact with manually reviewed expected impact.

## 11. Limits

This wave read the source files listed above and repository-recorded test evidence. It did not execute Python or Node tests, deploy n8n, call live orchestration endpoints, check licenses with counsel, or integrate code. The taskgraph test outcomes and pipeline self-test counts are cited as recorded claims from repository artifacts, not fresh test results.

**Bottom line:** AAPS already has a mature candidate for the mathematics of production dependencies in COMMONS. The next step is a read-only, version-pinned adapter and a domain-specific artifact graph—not another scheduler, not a second orchestration platform, and not a monolithic all-knowing engine.
