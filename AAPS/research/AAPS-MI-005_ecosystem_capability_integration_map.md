# AAPS-MI-005 — Ecosystem Capability & Integration Map

**Date:** 2026-12-17  
**Status:** REPOSITORY-VERIFIED SNAPSHOT / INTEGRATION PROPOSAL  
**Canonical AAPS workspace:** `rtynbirf/genesis-v05/AAPS/`  
**Scope:** 91 repositories visible under owner `rtynbirf`; detailed source inspection of the AAPS workspace and selected high-relevance repositories; targeted tree reconnaissance of 22 repositories. This is a bounded ecosystem map, not a claim that all 91 repositories have received a full source, runtime, license and test audit.

## 1. Executive conclusion

The account is not a blank slate and should not be treated as one. It already contains distinct systems with complementary responsibilities:

1. **AAPS** — the intended cross-project animation production control plane; its canonical workspace is explicitly declared in its own README.
2. **GENESIS v0.5** — an existing operator/meta-system and a concrete production implementation for the pilot series «А ПОЧЕМУ?», including production gates, evidence, assets, validators, audio, animatic and release artifacts.
3. **COMMONS** — shared organism infrastructure: manifest/organ model, memory, external pipeline boundary, taskgraph, licensing/immunity, evidence and system lifecycle patterns.
4. **POLYMATH OS** — execution environment, human decree/authority model, agent/runtime, CI/repository delivery, browser and operational infrastructure.
5. **SINGULYAR** — a separate offline karaoke product ecosystem with communication, capability, contract and human-consent mechanisms that may provide narrowly scoped architectural patterns; it is not the AAPS product host.
6. **Specialist repositories** — graph propagation, multi-agent coordination, voice/audio data, video-platform intelligence, capability/tool atlases, universal-agent experiments and governance/security mechanisms.

**The right architecture is a federation of existing systems connected through explicit, versioned adapters—not a monolith and not a second copy of every donor.** AAPS owns animation-specific contracts, production-cycle orchestration policy, creative domain semantics and cross-project integration. Existing repositories retain ownership of their own engines and product state.

## 2. Canonical location and repository boundaries

The AAPS README explicitly states:

`rtynbirf/genesis-v05/AAPS/`

It also states that AAPS is a reusable, cross-project production system; the existing `GENESIS/production/apo-chemu/` tree is a concrete project-specific production contour, not the AAPS architecture itself. Existing GENESIS and «А ПОЧЕМУ?» files must not be silently rewritten; connection to a specific series is through a separately verified adapter.

This resolves the canonical-home question at the repository level. It does **not** make every sibling repository an AAPS submodule or authorize code copying.

## 3. Ecosystem topology

### 3.1 Logical layers

| Layer | Primary owner / repository | What it owns | AAPS relationship |
|---|---|---|---|
| Animation production control plane | `genesis-v05/AAPS/` | Cycle contracts, domain handoffs, animation production policies, adapter contracts, integration map | Canonical AAPS home |
| Production pilot / project data plane | `genesis-v05/GENESIS/production/apo-chemu/` | Series-specific briefs, episodes, storyboards, visual canon, characters, audio, animatic, gates, assets, release manifests | First integration target via project adapter |
| Operator / meta-evolution | `genesis-v05` root | Capability model, operator/genesis evolution, fixed-point and reconciliation experiments | Adjacent substrate; not a replacement for AAPS |
| Shared organism infrastructure | `commons` | Organ registry, manifests, memory, taskgraph, evidence, pipeline boundary, licensing and lifecycle patterns | Shared services via narrow adapters |
| Execution / agent operating environment | `polymath-os` | Decree/authority model, execution kernel, agents, CI, repository operations, browser and infrastructure | Candidate executor/runtime; not creative authority |
| Communication / capability patterns | `singulyar` | Human-first intent, capability composition, explicit consent, representation/transport separation | Pattern/code donor only after domain and license review |
| Agent coordination experiments | `polymath-multiagent`, `universal-agent`, `cell-swarm` | Agent coordination, tool/runtime experiments, tests, memory and peer protocols | Candidate execution/evaluation components; avoid duplicate agent runtime |
| Graph planning | `commons/taskgraph`, `task-graph-propagator` | Generic DAG propagation, path/schedule/criticality calculations | One generic graph authority; AAPS domain graph is an adapter/schema |
| Media intelligence | `voice-atlas-llm`, `global-video-platforms-registry` | Voice/audio datasets and evaluation; platform registry and evidence | Research/data sources, not production authority |
| Capability and tool discovery | `polymath-tools-atlas`, `polymath-atlas`, `polymath-atlas-v107`, `global-practice-atlas` | Tool, practice and capability discovery/curation | Discovery inputs; AAPS retains its own typed capability view |
| Governance, integrity and provenance | `repo-doctrine`, `github-doctrine`, `invariant-manifest`, `assembly-protocol`, `release-vault`, `rent-mechanism-q43` | Repository rules, manifests, invariants, release evidence, caveat/risk registries | Reuse governance patterns; no parallel policy engine |
| Specialized/experimental systems | Other repositories in the account inventory | Domain-specific products, experiments, tools and prototypes | Not integrated until capability and ownership are evidenced |

### 3.2 Core integration principle

AAPS is the **domain control plane**, not the universal owner of all execution. The system that owns a capability continues to own its implementation and lifecycle. AAPS references it through:
- stable capability ID and version;
- repository and pinned commit/release;
- machine-readable input/output contract;
- permission and approval boundary;
- provenance and evidence references;
- health/compatibility state;
- adapter and rollback strategy.

A repository name, README claim, workflow filename or prototype is not sufficient evidence of a production capability.

## 4. Verified capability map

Status vocabulary:
- **VERIFIED SOURCE** — source file or explicit repository contract inspected.
- **REPORTED TEST EVIDENCE** — tests/results described in repository artifacts, not rerun in this wave.
- **CANDIDATE** — plausible donor identified, not approved for integration.
- **UNKNOWN** — requires source, runtime, license or ownership audit.

| Capability | Existing location | Evidence / state | Recommended AAPS treatment |
|---|---|---|---|
| Cross-project animation cycle registry | `genesis-v05/AAPS/` | AAPS README and research inventory; full Master Cycle Registry not present in the inspected tree | AAPS owns it; reconstruct only with provenance and owner approval |
| Episode production gates G0–G7 | `genesis-v05/GENESIS/production/apo-chemu/` | Gates document and machine-readable pipeline; sign-off field separated from automated PASS | Adapt the gate semantics through a series adapter; keep project-specific gate data in GENESIS |
| Evidence-linked production state | GENESIS pipeline JSON, release manifests, decision/issue logs | Source explicitly requires non-empty evidence and distinguishes signoff | Reuse the evidence/state pattern; define a versioned AAPS artifact contract |
| Scientific/safety/storyboard/wardrobe validation | GENESIS validators | Validator source and recorded report; reported 12 PASS / 0 FAIL / 0 WARN in one repository run | Reuse domain checks after schema extraction; do not generalize series-specific assumptions blindly |
| Audio/voice production | GENESIS audio cue sheets, voice cards, audio assets; `voice-atlas-llm` | Existing audio assets/manifests and voice dataset/evaluation scripts found | GENESIS is current production owner; voice-atlas is a research/evaluation donor pending quality/licensing review |
| Animatic/timing | GENESIS animatic report/timing/audio/video; SINGULYAR pilot | Actual project animatic artifacts and a separate HTML pilot exist | Prefer GENESIS's current artifact contract as production evidence; pilot is UI/prototype reference only |
| Visual canon / character model sheets | GENESIS character and visual canon assets | README and production manifest identify approved visual canon/model sheets | Project adapter consumes versioned canon; AAPS identity package must not overwrite project approval |
| Generic dependency graph / critical path | COMMONS `taskgraph`; standalone `task-graph-propagator` | Accepted SPEC-0011/ADR-0018, implementation/tests and report in COMMONS; standalone README describes COMMONS extended body | One shared graph solver; AAPS read-only adapter first |
| External workflow orchestration | COMMONS SPEC-0007 / n8n reference | Explicitly external, allowlisted and fail-closed; no embedded runtime | Replaceable runner adapter; AAPS owns event/permission/approval contracts |
| Agent execution/runtime | POLYMATH OS; `universal-agent`; `polymath-multiagent` | Runtime and tests visible in repository trees/README | Select one executor per use case; do not launch a new generic AAPS agent runtime |
| Capability composition and consent | SINGULYAR crystal composition / contracts | Source and test file inspected in prior wave; communication domain | Adapt capability declaration, human-choice and fallback semantics; do not import karaoke intents/primitives |
| Repository write/verify lifecycle | POLYMATH OS `tooling/pipeline` | Nine-step delivery pipeline README and self-test source | Reuse for repo changes where permissions allow; separate from render/media release |
| Provenance, integrity and manifests | COMMONS, POLYMATH OS, `invariant-manifest`, `release-vault`, `repo-doctrine` | Multiple manifest, integrity, workflow and governance artifacts identified | Reuse compatible mechanisms; map schema and avoid competing ledgers |
| Video platform intelligence | `global-video-platforms-registry` | CSV/JSON/XLSX/ZIP/PDF registry outputs and build scripts identified | Research/distribution metadata source; not a video encoder or publisher |
| Render/compositing engine | AAPS dossiers RI-017/VFX-018; donor repos not yet proven | Research concepts exist; no verified end-to-end render engine found in inspected sample | Keep capability UNKNOWN; next targeted source audit required |

## 5. Production flow: current implementation vs AAPS target

The current GENESIS series pipeline already demonstrates a real, evidence-bearing production contour:

`science + safety → screenplay → direction/visual canon/storyboard → voice/music/SFX → animatic → final master/derivatives → release/provenance`

Its machine-readable gate model explicitly separates automated evidence from human sign-off. The inspected production manifest also shows that an artifact may exist while a gate remains BLOCKED pending human acceptance. This is an important invariant.

AAPS should not replace this pipeline. It should define a reusable domain contract and a project adapter:

1. AAPS cycle plan references the project, episode and artifact IDs.
2. The project adapter reads the existing GENESIS pipeline, gate evidence and asset manifests.
3. AAPS dependency planning uses the shared graph service in read-only mode.
4. Domain validators remain owned by the relevant production/asset domain.
5. Human sign-offs remain explicit and are never inferred from an automated PASS.
6. Only a separately authorized execution adapter can trigger writes/renders/uploads.
7. Release evidence is returned to the project owner and preserved in its release manifest.

### 5.1 Proposed integration boundary

`AAPS Cycle Contract ↔ Project Adapter ↔ GENESIS Production Manifest / Artifacts`

`AAPS Dependency View → COMMONS Taskgraph (read-only) → Proposed Impact / Schedule`

`AAPS Execution Request → Authorized Runner Adapter → POLYMATH OS / External Orchestrator`

`Domain QC → GENESIS / specialist validators → Evidence → Human Approval`

The graph solver, workflow runner and agent executor are not approval authorities.

## 6. Repository inventory: 91 repositories visible

The authenticated repository listing returned 91 repositories for owner `rtynbirf`. This is the account inventory snapshot for this wave. It is not a statement that all repositories were read in depth.

### 6.1 Detailed reconnaissance in this wave

The following 22 repositories received targeted tree inspection; selected source files/READMEs were read for the high-relevance subset:

- `genesis-v05` — AAPS, GENESIS and production pipeline.
- `commons` — taskgraph, organs, pipeline, memory and governance.
- `polymath-os` — execution/runtime and repo delivery.
- `singulyar` — product boundaries and capability/communication mechanisms.
- `task-graph-propagator` — standalone graph implementation.
- `polymath-multiagent` — orchestration, integrations and test surface.
- `universal-agent` — agent runtime and tests.
- `global-video-platforms-registry` — video platform dataset/build scripts.
- `voice-atlas-llm` — voice/audio datasets and evaluation.
- `os-forge` — DAG/forge workflow leads.
- `nous` — agent roles, forge and release workflows.
- `repo-doctrine` — repository governance and integrity workflows.
- `uace-pml` — contract registry and tests.
- `cell-swarm` — genome/blood/peer mechanisms.
- `rent-mechanism-q43` — caveat/risk registry.
- `polymath-atlas` — knowledge atlas.
- `polymath-atlas-v107` — versioned atlas.
- `polymath-tools-atlas` — tool/agent inventory.
- `global-practice-atlas` — practice discovery.
- `meta-layer-kit` — meta-layer prototype.
- `polymath-core` — core library and smoke tests.
- `phoenix-engine` — engine prototype and smoke tests.

### 6.2 Full owner inventory (names only; unclassified repositories remain UNKNOWN)

`cell65-host`, `singulyar`, `singulyar-llm`, `polymath-os`, `H-PE11-PHOENIX`, `rtynbirf.github.io`, `global-video-platforms-registry`, `voice-atlas-llm`, `ruvson-lyrics`, `ruvson-rse2`, `karaoke-dream`, `os-forge`, `nous`, `windows-chronicle`, `repo-doctrine`, `github-runbook`, `commons`, `domovoy-tweaker`, `polymath-atlas-v107`, `neutral-browser`, `uace-pml`, `task-graph-propagator`, `rent-mechanism-q43`, `red-thread-debt-audit`, `cell-swarm`, `polimat-task174`, `polymath-tools-atlas`, `.github`, `agryp`, `runtime-protocol`, `web-evolution-1991-2026`, `language-through-the-ages`, `universal-agent`, `edinyy-svod`, `release-vault`, `cell-rs`, `markitdown`, `polimat-hub`, `rtynbirf`, `polymath-gen`, `revo`, `polymath-stckg-core`, `uace-polymat`, `combain-v2`, `polymath-atlas`, `domovenok`, `polymat-hive`, `polymath-multiagent`, `POLYMATH-ATLAS-GESTALT-CANON`, `yazyk-skvoz-epohi`, `domovoy-ritual`, `linguistic-code`, `khozyain`, `github-doctrine`, `ekonomika`, `uace`, `lean-canon`, `domovoy`, `ekspozicii`, `ruvson`, `polymath-core`, `index`, `free-man`, `hologram`, `door-zero`, `singulyar-a0-audit`, `fond-host`, `lex-naturae`, `karta`, `kb`, `code`, `invariant-manifest`, `lfs-core`, `repo-seed`, `assembly-protocol`, `dogovor`, `relomat`, `global-practice-atlas`, `inv-automat`, `meta-layer-kit`, `factum`, `noosetka`, `meta`, `nemoy-svidetel`, `genesis-v05`, `lex-domus`, `disciplina-myshleniya`, `mirror-vault`, `svobodny-dom`, `phoenix-engine`.

Uninspected entries above remain UNKNOWN; repository names are not capability evidence. Some repositories may be products or data stores unrelated to animation.

## 7. Integration readiness and priority

| Priority | Candidate | Readiness | Next proof required |
|---|---|---|---|
| P0 | GENESIS production adapter | High as a pilot boundary; adapter not yet built | Define read-only schema mapping and test against current manifest |
| P0 | COMMONS taskgraph adapter | High as a planning candidate; integration not built | Pin commit, compare API/lineage, license and run upstream tests |
| P1 | POLYMATH OS execution/repository delivery | Candidate with existing documented mechanisms | Permission model, non-production sandbox and action audit |
| P1 | COMMONS external workflow runner | Candidate / external service | Live endpoint, secrets/credentials held by owner, allowlist and fail-closed test |
| P1 | GENESIS validator/evidence reuse | High for series, medium for reusable contracts | Extract stable schemas and separate project-specific assumptions |
| P2 | SINGULYAR capability/consent patterns | Pattern donor | License review and domain adapter; no direct product coupling |
| P2 | Voice Atlas | Data/research candidate | Dataset rights, provenance, evaluation protocol and model compatibility |
| P2 | Global Video Platforms Registry | Research data candidate | Dataset freshness, evidence, schema and intended distribution use |
| P3 | Multi-agent / universal-agent alternatives | Unselected candidates | Comparative benchmark against existing POLYMATH OS executor; avoid parallel runtime |
| P3 | Render/VFX engine donors | UNKNOWN | Dedicated source audit of actual renderer, compositor, asset graph and tests |

## 8. Proposed canonical integration contracts

These are proposed contracts for the next design stage, not approved implementations:

- **CapabilityDescriptor:** `capability_id, owner_repo, version, commit, inputs, outputs, permissions, health, evidence, license`.
- **ArtifactRef:** `artifact_id, type, version, producer, consumer, uri/path, checksum, status, provenance`.
- **CycleRun:** `run_id, cycle_id, cycle_version, inputs, outputs, state, started_at, completed_at, evidence_refs`.
- **GateDecision:** `gate_id, subject_ref, validator_results, human_signoff, authority, decision, timestamp, evidence_refs`.
- **ChangeImpact:** `changed_ref, affected_cycles, affected_artifacts, critical_path_delta, blockers, proposed_actions`.
- **ExecutionRequest:** `request_id, action, target, permissions, approval_ref, idempotency_key, rollback_plan`.

All contracts require schema versioning, unknown-field policy, deterministic serialization, stable IDs, provenance and compatibility tests. A capability may be discovered without being executable. An execution request is not permission. A successful tool call is not a verified production result.

## 9. Architecture decisions recommended for owner approval

1. **One owner per responsibility:** AAPS owns animation-domain orchestration and contracts; donor repositories own their engines; GENESIS owns «А ПОЧЕМУ?» project state and assets.
2. **Read-only integration first:** initial adapters may inspect, normalize and report. They may not mutate donor systems or trigger production.
3. **One generic DAG solver:** use COMMONS taskgraph; do not build a parallel generic scheduler.
4. **No generic agent runtime in AAPS:** evaluate POLYMATH OS and existing agent systems; choose via benchmark and policy fit.
5. **Separate planning from execution and approval:** graph and agents propose; validators produce evidence; authorized humans approve; explicit executors act.
6. **One source of truth per artifact:** references and adapters connect systems; no shadow copy unless immutable snapshotting is required and provenance is retained.
7. **No status laundering:** reported tests, source inspection, live runtime checks and human approvals remain distinct states.
8. **Unknown is a valid state:** uninspected repositories and unverified capabilities must remain UNKNOWN rather than being assigned a guessed role.

## 10. Next work package — AAPS-MI-006

The next wave should stop broad name-based discovery and move to contract-level verification:

1. Read the full GENESIS production schema and validator interfaces; build a read-only AAPS project adapter prototype.
2. Pin COMMONS taskgraph to a commit and compare its API against the standalone `task-graph-propagator`; run tests in a controlled environment.
3. Read POLYMATH OS execution contracts and compare with `universal-agent` and `polymath-multiagent`; choose one execution boundary, not three.
4. Audit licensing, data rights and provenance for voice/video datasets.
5. Search the remaining 69 repositories by source and manifest, then update each capability row with evidence, owner, version, license, tests and confidence.
6. Produce a machine-readable capability registry and integration dependency graph from verified facts only.
7. Propose, but do not execute, the first end-to-end integration: AAPS reads GENESIS project state, COMMONS computes impact, a human reviews the plan, and no render/release mutation occurs.

## 11. Evidence and limitations

Primary repository evidence read in this wave:
- `genesis-v05/README.md` and `genesis-v05/AAPS/README.md`;
- `AAPS-MI-001`, `AAPS-MI-002`, `AAPS-MI-003`, `AAPS-MI-004`;
- GENESIS production pipeline README, machine-readable pipeline manifests and project registry;
- selected README/tree evidence from COMMONS, POLYMATH OS, SINGULYAR, Task Graph Propagator, Universal Agent, Polymath Multiagent, Voice Atlas, Global Video Platforms Registry, Repo Doctrine, Cell Swarm and other reconnaissance targets.

The account listing contained 91 repositories. This wave inspected trees for 22 selected repositories and read selected files for a smaller subset. It did not clone or execute all repositories, rerun their test suites, establish all licenses, verify live services or prove all listed candidates production-ready. The reported GENESIS validator result and upstream test counts are repository-recorded evidence, not fresh test runs here.

**Bottom line:** The ecosystem already has a production pilot, a generic graph engine, shared organism infrastructure, agent/execution systems, repository delivery, capability/consent patterns, media research datasets and governance mechanisms. AAPS should connect these existing owners through versioned, auditable adapters. The next concrete deliverable is a read-only GENESIS adapter plus a pinned COMMONS taskgraph adapter—not another engine.
