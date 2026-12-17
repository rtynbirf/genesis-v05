# AAPS-MI-001 — AAPS Mechanism Inventory & Reuse Audit (Wave 1)

**Date:** 2026-12-17  
**Status:** VERIFIED INVENTORY SNAPSHOT / REUSE PROPOSALS — not an integration approval.  
**Canonical AAPS home:** `rtynbirf/genesis-v05/AAPS/`  
**Scope:** AAPS research catalogue; current GENESIS × «А ПОЧЕМУ?» production implementation; selected reusable mechanisms in SINGULYAR, POLYMATH OS, Task Graph Engine and UniversalAgent.  
**Method:** read live repository files and source code where relevant; classify each requirement as reuse/adapt/adapter/gap/unknown. This is Wave 1, not a claim that every file in all 91 account repositories has been exhaustively audited.

## 1. Executive conclusion

AAPS does **not** start from an empty architecture. The account already contains working or partially working mechanisms for:

- staged production gates G0–G7, evidence paths, human sign-off and sequential progression;
- production manifests, machine-readable episode passports, asset inventories and release provenance;
- independent technical audio/visual QC and media metadata checks;
- validators for artifact existence, scientific evidence, JSON/card consistency, acceptance honesty, wardrobe continuity, roadmap arithmetic, gate coverage and registry integrity;
- human-intent preservation, capability/policy checks, explicit execution states, unknown-state handling, bounded idempotent retry, recovery and hash-linked evidence;
- DAG/task graph propagation, reachability, critical path, scheduling, bottleneck and property-based tests;
- autonomous agent execution loop, tools, task queue, memory, step/time/resource budgets;
- SINGULYAR human-first intent, communication/representation/transport separation, contracts, consent and audit patterns.

Therefore the planned AAPS Quality Intelligence and significant parts of PROD-024 overlap with existing systems. **Do not create a new Quality OS, generic DAG engine, generic agent runtime, generic evidence ledger, or human approval mechanism until the existing implementations have been evaluated and mapped.**

The next AAPS architecture should be a thin domain-specific composition of proven mechanisms plus adapters, not a replacement platform.

## 2. AAPS catalogue inventory

The AAPS README currently lists the following research dossiers. Their presence is verified from the repository tree and README; this table records their declared domain, not a complete code-level audit of every claim inside each dossier.

| Existing dossier | Declared responsibility | Reuse / overlap question |
|---|---|---|
| RI-011 Research Intelligence | Research and technology discovery | Use existing evidence/provenance and account-wide practice catalogues; don't build another general research registry. |
| WM-012 World Model | Multimodal world model | Keep world state/domain semantics separate from production workflow state. |
| WLD-023 Persistent Environment | Persistent world/entity state | Treat as WM-012 extension; no duplicate project-wide state ledger. |
| MO-013 Motion Intelligence | Motion and movement | Must connect to C14 animatic/timing and existing character/visual continuity gates. |
| FE-014 Facial & Emotional Intelligence | Facial performance/emotion | Compare against I74/I75 and existing character/acting controls before adding QA. |
| AU-015 Audio Intelligence | Sound and music design | GENESIS already has audio cue sheets, voice direction, stems, loudness/silence reports and independent sound QC. |
| ED-016 Editing Intelligence | Montage and editing | Reuse storyboard/animatic/timing, release build scripts and existing QC evidence. |
| RI-017 Rendering Intelligence | Render pipeline and optimization | Separate render execution/scheduling from generic task graph and production gates. |
| VFX-018 Compositing Intelligence | Compositing and effects | Reuse visual canon, artifact provenance and frame-level QC; identify actual VFX-specific gaps. |
| CA-019 Character Rigging | Rigging and performance | Must not duplicate character identity/continuity package or general visual validation. |
| ACT-020 Character Acting | Acting and behavior | Must not duplicate narrative/character behavioral models; define shot/acting-specific acceptance only. |
| CI-021 Character Intelligence | Character personality | Existing I74 identity package is the identity owner; I74 is not human account identity. |
| NAR-022 Narrative Intelligence | Story architecture | Existing screenplay, episode claim cards, science/safety constraints and C12/C14 context are relevant inputs. |
| PROD-024 Production Orchestration | Cross-cycle production coordination | Re-scope around existing G0–G7 gates, evidence, state manifests, Task Graph Engine and SINGULYAR/POLYMATH execution patterns. |
| SINGULYAR-REUSE-001 | Reuse audit | Existing first audit; this document extends the comparison to GENESIS and selected account mechanisms. |

**Known architecture context from the project history:** C12 Composition Blueprint precedes C16 visual embodiment; C14 models storyboard/animatic timing and continuity; C16 owns visual generation checks and Generation Record; I74 owns character identity; I75 owns style identity; C17 owns Visual Bible. These responsibilities must be treated as existing owners, not recreated as generic QA modules. Their current full specifications and Master Cycle Registry still need a repository-level completeness check before final dependency claims.

## 3. Verified GENESIS production mechanisms already in place

Primary source area: `GENESIS/production/apo-chemu/`. This is a concrete production implementation for one series, not automatically a reusable AAPS product. It is nevertheless the strongest in-repository implementation evidence for production gates and quality.

### 3.1 Stage gates and human sign-off

`PRODUCTION_GATES_G0_G7.md` defines eight sequential gates:
- G0 science claims and evidence;
- G1 safety;
- G2 screenplay/editorial;
- G3 direction, visual canon, model sheets, storyboard and wardrobe;
- G4 voice/music/SFX, rights and balance;
- G5 animatic, timing and pacing;
- G6 final master and derivatives;
- G7 release, provenance and acceptance.

The gate contract explicitly distinguishes automated/self-check PASS from human sign-off. PASS is not a substitute for human acceptance. The production pipeline JSON stores per-episode gate states, evidence paths, responsible actor and sign-off fields. G6 can remain BLOCKED while a technical build exists and human acceptance remains pending.

**Reuse decision:** adapt this gate model as a production-stage domain pattern. Do not copy episode-specific G0–G7 names into every AAPS cycle. AAPS needs a mapping from its own cycle contracts to production gates and explicit sign-off policy.

### 3.2 Validators

`PRODUCTION_VALIDATOR.py` has 10 numbered validation families (V01–V10):
- required artifact presence;
- scientific claim evidence and applicability limits;
- screenplay required sections and must-not-say constraints;
- episode JSON ↔ science-card consistency;
- acceptance honesty;
- roadmap weighted-progress arithmetic;
- cross-episode wardrobe anchors;
- decision registry existence/structure;
- G0–G7 gate coverage;
- episode JSON parse/schema essentials.

The recorded report `VALIDATOR_REPORT_2026-12-17.txt` reports **12 PASS / 0 FAIL / 0 WARN** for that recorded run. This is a repository report, not a fresh execution by this audit. The validator is explicitly scoped to the series; it does not prove all visual, audio, narrative or release properties.

A second pipeline validator (`validate_pipeline.py`, referenced by the pipeline README/JSON) checks gate evidence, state progression and configuration. It is a distinct mechanism from `PRODUCTION_VALIDATOR.py`; keep their responsibilities explicit and avoid creating a third overlapping validator.

**Reuse decision:** reuse the validation pattern and specific checks where relevant, but generalize only after extracting stable schemas and separating episode-specific assumptions. Do not claim the existing validator is a universal AAPS QA engine.

### 3.3 Independent QC and release evidence

EP001 has separate sound and visual QC reports. The sound report records ffprobe media properties, loudness/true-peak, RMS windows, dialogue/music/SFX timing and subtitle alignment. The G6 acceptance report records frame/contact-sheet inspection, canon checks, derivative comparison, file hashes and independent reviewers. The release manifest records source artifacts, builder script, technical deliverables, rights/provenance and pending human acceptances.

**Reuse decision:** adopt the pattern “builder output ≠ accepted output”; keep technical verification, independent domain QC and human sign-off as distinct evidence types. Reuse manifest/hash/provenance structures rather than inventing a parallel artifact ledger.

### 3.4 Production state is not a single percentage

The pipeline distinguishes per-episode gate status, deliverable status, technical build, sign-off and release state. GENESIS repository/kernel readiness is also explicitly separated from series readiness.

**Reuse decision:** AAPS dashboards must not collapse project health into one average score. Preserve domain status, evidence, blocked reason, owner and approval state separately.

### 3.5 Evidence boundary and known inconsistency

The inspected source set contains documentation drift: `PRODUCTION_PIPELINE_README.md` describes v1.2 and still says model sheets are PROPOSED, while the current `PRODUCTION_PIPELINE.json` is v1.5 and records the model sheets as CANON under a later decision. This audit does not silently reconcile or alter the series documents. It records the mismatch as a documentation-consistency issue for the series owner/its own issue registry.

Also, the recorded 12/12 report does not mean G6 or release is complete. The pipeline explicitly records G6 BLOCKED pending human review/sign-off and G7 NOT_STARTED for EP001.

## 4. Reusable mechanisms found in selected account repositories

### 4.1 SINGULYAR — human intent, contracts and communication semantics

Source: `rtynbirf/singulyar`, branch `rumu`; detailed first-pass findings are in SINGULYAR-REUSE-001.

Reuse candidates:
- Human-first intent and explicit human decision ownership;
- separate person, device capability, session and representation;
- semantic event independent from communication transport;
- explicit contracts, capability registry and default-deny;
- manifest-before-bytes, integrity verification and accept/reject;
- honest state transitions, explicit UNKNOWN and append-only evidence.

**AAPS adaptation:** preserve creative intent independently from the AI tool/provider used to execute it; represent approval requests and artifact handoffs as typed objects; do not treat transport acceptance as artifact acceptance. Character identity (I74) must remain distinct from human identity (SINGULYAR ·19).

**Boundary:** SINGULYAR is not a complete animation production scheduler or render farm. A prototype contour must not be described as a fully deployed secure transport.

### 4.2 POLYMATH OS — durable intent execution, policy and recovery

Sources:
- `rtynbirf/polymath-os/runtime/docs/TECHNICAL_SPEC.md`
- `runtime/src/` including execution/policy/audit modules
- `runtime/docs/TEST_REPORT.md`

The technical specification already defines Intent, Capability, Execution, Observation, Evidence and Policy; explicit state transitions including UNKNOWN and WAITING_FOR_HUMAN; exactly-one-effect confirmation; UNAVAILABLE ≠ ABSENT; bounded retry only for idempotent actions; write-ahead event recording; restart rehydration and recovery; consent not restored after restart; and hash-linked event ledger.

The report records a test run dated 2026-11-06. README badges and later documentation may advertise newer test counts; this audit does not treat an old report as current CI evidence.

**AAPS adaptation:** use this as a reference/possible shared runtime for consequential tool actions and stateful production operations. Do not duplicate its intent/execution/evidence/policy primitives in PROD-024. Verify compatibility, current tests, scope and production-readiness before integration.

### 4.3 Task Graph Engine — graph semantics and scheduling mathematics

Source: `rtynbirf/task-graph-propagator`.

The repository documents a stdlib-only task graph engine supporting graph propagation, reachability/closure, DAG topological traversal, critical path and schedule, latest dates/slack, shortest route, path count, reliability/Viterbi and bottleneck/capacity views through semiring choices. It includes deterministic property-based tests with fixed seeds and naive independent oracles.

**AAPS adaptation:** use this as the first candidate for graph semantics, dependency reachability and critical-path calculations. Do not implement a second general DAG engine inside PROD-024. AAPS-specific artifact freshness, version compatibility, invalidation and production policy may need an adapter or extension, after testing.

### 4.4 UniversalAgent — agent loop and bounded tool execution

Source: `rtynbirf/universal-agent`.

The README describes a model-agnostic LLM core, a solve loop (analysis → plan → action → reflection), typed tool registry, task queue/daemon, four memory contours, JSON action protocol and step/time/CPU/memory limits. README advertises 36/36 tests, but this audit has not independently run them or checked the latest CI SHA.

**AAPS adaptation:** candidate executor/worker implementation for bounded specialist tasks. It is not a substitute for a durable production workflow coordinator, art-direction system or policy authority. Evaluate rather than embed blindly.

### 4.5 GENESIS v0.5 — evolution, fixed points, typed capabilities and witness

Source: `rtynbirf/genesis-v05` root modules and README.

The repository describes a meta-operator, typed capabilities carrying contract hash and version, emergence detection through executable checks, reconciliation, and an independent witness with six verdicts. Root AGENTS.md protects the existing engine and witness and requires fail-closed behavior.

**AAPS adaptation:** treat GENESIS as a candidate for bounded evolution/reconciliation and independent verification of proposed system changes. Never weaken or duplicate its witness. Do not conflate GENESIS kernel readiness with production-series readiness.

## 5. Requirement-to-mechanism map

| AAPS requirement | Existing owner/mechanism | Classification | What AAPS should do |
|---|---|---|---|
| Human intent and creative authority | SINGULYAR Human-First; POLYMATH OS Intent/Policy | **ADAPT** | Carry intent, constraints and consent in a typed envelope; AAPS owns creative role/approval mapping. |
| Capability and tool selection | SINGULYAR capability registry; POLYMATH OS Capability | **REUSE / ADAPT** | Reuse capability declaration semantics; add DCC/model/render capability adapters. |
| Agent execution loop | UniversalAgent | **EVALUATE ADAPTER** | Reuse executor if tests and runtime constraints fit; don't create another generic agent loop. |
| Durable execution/recovery | POLYMATH OS execution state machine | **REUSE PATTERN / VERIFY IMPLEMENTATION** | Pilot on one non-destructive task; verify crash/restart and unknown external outcome. |
| Generic DAG/critical path | Task Graph Engine | **REUSE CANDIDATE** | Benchmark and validate against AAPS dependency examples before integration. |
| Production gates | GENESIS G0–G7 | **ADAPT** | Map AAPS cycle outputs to stage gates; retain human sign-off as separate state. |
| Artifact manifest, hashes, lineage | GENESIS release manifests; SINGULYAR ·30 | **REUSE / ADAPT** | Standardize a versioned artifact envelope, preserve producer/input provenance. |
| Quality validation | GENESIS V01–V10 and pipeline validator | **ADAPT** | Extract generic validators and add domain-specific visual/audio/motion checks only where absent. |
| Independent visual/audio QC | EP001 agent QC and acceptance reports | **REUSE PATTERN** | Keep independent reviewer evidence separate from creator's self-check. |
| Character identity and style continuity | I74/I75, C17, existing character/visual bibles | **EXISTING AAPS OWNER** | No new identity or style QA subsystem; connect evidence to owner cycles. |
| Story/science/safety acceptance | NAR-022 context + GENESIS G0/G1/G2 | **ADAPT** | Keep scientific claims and safety as domain gates, not generic image-quality scores. |
| Render farm scheduling | RI-017 research; no verified in-house render scheduler found in this wave | **UNKNOWN / POSSIBLE GAP** | Investigate existing render adapters/tools and workload before selecting OpenCue or another backend. |
| DCC integration and publishing | Existing GENESIS build scripts/manifests; AYON not yet integrated | **UNKNOWN** | Inventory Blender/other DCC scripts and publish conventions before building adapters. |
| Visual defect root cause and repair | Existing issue/decision logs; independent QC | **PARTIAL / GAP TO TEST** | Determine if existing defect taxonomy and impact analysis are enough; add only shot/asset-specific missing logic. |
| Motion-quality objective metrics | MO-013 + C14 timing/continuity | **UNKNOWN / DOMAIN GAP CANDIDATE** | Define measurable motion criteria from current animatic/shot artifacts before adding a new engine. |
| Release readiness | GENESIS G6/G7, manifest, human acceptance | **ADAPT** | Do not duplicate release gates; separate technical readiness from human/platform approval. |
| Observability/production metrics | Existing run reports, logs, GENESIS witness, runtime telemetry patterns | **PARTIAL** | Reuse evidence sources; identify missing cross-project aggregation only after baseline. |

## 6. Re-scope of PROD-024

The original PROD-024 concept correctly identifies production-wide coordination as a distinct concern, but its proposed component list overstates how many generic primitives are absent.

**Keep as AAPS-specific orchestration responsibilities:**
- mapping AAPS cycle contracts to production-stage work;
- cross-cycle readiness and dependency policy;
- artifact-version impact analysis and targeted invalidation;
- production-specific priority, deadline and human review queue;
- adapters to domain cycles, DCCs, render backends and asset stores;
- production dashboard that preserves domain-specific states and evidence.

**Do not rebuild:**
- general task graph / critical-path mathematics (Task Graph Engine candidate);
- generic intent/capability/execution/evidence/policy state machine (POLYMATH OS candidate);
- human-first intent and transport-independent communication semantics (SINGULYAR);
- generic agent loop and tool registry (UniversalAgent candidate);
- stage gates, evidence and independent QC patterns (GENESIS production implementation);
- character/style identity and visual continuity owners (I74/I75/C17).

**Still unproven gaps:**
- cross-project durable orchestration at studio scale;
- render-farm backend integration and GPU/license-aware dispatch;
- DCC adapter interoperability and publish transactions;
- artifact invalidation based on semantic field-level changes;
- shot-level motion/performance quality measurement;
- reliable automated repair that does not alter approved artistic intent.

PROD-024 should be revised after this inventory, not promoted to a new production cycle yet.

## 7. Re-scope of planned Quality Intelligence

The planned standalone Quality Intelligence cycle is **not justified yet**. A substantial quality system already exists:
- G0–G7 production gates;
- V01–V10 material validator;
- pipeline validator;
- visual/audio independent QC;
- acceptance and release manifest;
- AAPS visual identity and continuity owners (C16/C17/I74/I75);
- SINGULYAR/POLYMATH evidence, policy and state semantics.

Recommended path:
1. Build a **Quality Coverage Matrix**, not a new quality engine.
2. Map each AAPS artifact type to its owner, validator, independent reviewer and human sign-off.
3. Identify uncovered properties: motion, facial acting, narrative comprehension, accessibility, localization, rights, delivery platform constraints and regression impact.
4. Reuse the existing validators and contracts where possible.
5. Add only missing domain validators as modules owned by the relevant cycle.
6. Keep one quality dashboard/summary as a view over evidence, not a second source of truth.

## 8. Duplicate-risk register

| Proposed new thing | Existing overlap | Risk | Disposition |
|---|---|---|---|
| New Quality OS / Quality Intelligence engine | G0–G7, V01–V10, pipeline validator, independent QC, C16/C17/I74/I75 | High | Do not create; coverage audit first. |
| New universal DAG engine | Task Graph Engine | High | Reuse candidate; test adapter. |
| New agent runtime | UniversalAgent and POLYMATH OS runtime | High | Evaluate existing implementations. |
| New approval framework | SINGULYAR intent/consent + POLYMATH OS WAITING_FOR_HUMAN + GENESIS sign-off | High | Compose existing semantics; AAPS adds roles/policies. |
| New evidence/provenance ledger | POLYMATH OS hash-linked ledger + SINGULYAR manifests + GENESIS release manifests | High | Reuse/bridge; don't create a parallel ledger. |
| New character/style QA | I74/I75/C17/C16 | High | Keep current owners. |
| New render scheduler | RI-017 + unknown external backend | Medium | Only if backend gap confirmed. |
| New motion-quality engine | MO-013/C14 | Medium | Define acceptance gaps first. |

## 9. Integration sequence recommended

**Phase A — Inventory closure**
- complete detailed reading of all AAPS research dossiers and full Master Cycle Registry;
- map all existing artifacts, validators, tests and owners;
- inspect the relevant implementation files and latest CI runs for each candidate donor;
- record version, branch, SHA and evidence.

**Phase B — Contract mapping**
- define the minimal AAPS adapter contracts to existing intent, capability, artifact, execution, evidence and approval primitives;
- preserve separate namespaces for human identity, character identity, style identity, world entity and production artifact;
- define status semantics and compatibility/version rules.

**Phase C — One vertical pilot**
- one sequence, two or three shots;
- use existing GENESIS gates and artifacts;
- use Task Graph Engine for dependency calculations (if validated);
- use POLYMATH OS execution/evidence semantics for one bounded non-destructive action (if validated);
- keep a human approval gate;
- inject a worker failure and an upstream artifact revision;
- measure duplicate effects, stale artifact detection, recovery, provenance, quality and manual effort.

**Phase D — Decision**
- compare the pilot against current manual pipeline;
- accept, adapt, reject or defer each donor mechanism;
- only then revise PROD-024 and decide whether any new cycle is necessary.

## 10. Verification limits

Verified by repository content inspection in this wave:
- AAPS README and research catalogue in `genesis-v05`;
- GENESIS G0–G7 gate specification;
- current production pipeline JSON (v1.5) and gate/evidence/sign-off structure;
- PRODUCTION_VALIDATOR.py V01–V10 implementation;
- recorded validator report (12 PASS, 0 FAIL, 0 WARN);
- EP001 sound QC, visual/release acceptance and release manifest;
- SINGULYAR reuse audit and selected source files on branch `rumu`;
- POLYMATH OS technical spec, proven-audit source and historical test report;
- Task Graph Engine README and deterministic property-test source;
- UniversalAgent README;
- GENESIS v0.5 README and root AGENTS.md constraints.

Not verified:
- fresh execution of any donor repo tests during this audit;
- current CI status at exact HEAD for donor repos;
- all source modules and every test in donor repos;
- complete Master Cycle Registry and full specifications of all cycles;
- full account-wide audit of all 91 repositories;
- production suitability, security audit or integration of any donor into AAPS.

No external repo was modified. Only AAPS documentation is in scope for this audit.

## 11. Primary source references

### AAPS / GENESIS
- https://github.com/rtynbirf/genesis-v05/tree/main/AAPS
- https://github.com/rtynbirf/genesis-v05/blob/main/GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md
- https://github.com/rtynbirf/genesis-v05/blob/main/GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py
- https://github.com/rtynbirf/genesis-v05/blob/main/GENESIS/production/apo-chemu/VALIDATOR_REPORT_2026-12-17.txt
- https://github.com/rtynbirf/genesis-v05/blob/main/GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json
- https://github.com/rtynbirf/genesis-v05/blob/main/GENESIS/production/apo-chemu/PILOT_001_G6_ACCEPTANCE.md
- https://github.com/rtynbirf/genesis-v05/blob/main/GENESIS/production/apo-chemu/assets/release/ep001/qc/agent_sound_qc.md

### Existing donor mechanisms
- https://github.com/rtynbirf/singulyar/tree/rumu
- https://github.com/rtynbirf/singulyar/blob/rumu/js/%D0%BA%D0%BE%D0%BD%D1%82%D1%80%D0%B0%D0%BA%D1%82%D1%8B.js
- https://github.com/rtynbirf/polymath-os/tree/main/runtime
- https://github.com/rtynbirf/polymath-os/blob/main/runtime/docs/TECHNICAL_SPEC.md
- https://github.com/rtynbirf/task-graph-propagator
- https://github.com/rtynbirf/task-graph-propagator/blob/main/test_propagator_properties.py
- https://github.com/rtynbirf/universal-agent
- https://github.com/rtynbirf/genesis-v05

**Bottom line:** AAPS should become the domain-specific production intelligence that composes and governs existing organs. It should not become a second copy of the account's existing nervous system, task graph, execution runtime, evidence ledger or quality gates.
