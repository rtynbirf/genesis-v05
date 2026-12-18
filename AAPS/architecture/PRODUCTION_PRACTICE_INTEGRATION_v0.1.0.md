# AAPS Production Practice Integration Contract v0.1.0

**Status:** IMPLEMENTATION BASELINE — adapters and execution backends remain independently gated.  
**Scope:** integrate proven animation/VFX production practices by composing existing AAPS, GENESIS, COMMONS, POLYMATH OS and SINGULYAR mechanisms. This contract does not create replacement engines.

## Decision

AAPS is the production control plane. Domain systems remain owners of their own decisions and artifacts. AAPS composes their contracts, tracks lineage, computes dependency/impact views, routes work to an existing owner, and enforces approvals. It must not impersonate a renderer, DCC, sound workstation, asset manager, narrative editor, or human reviewer.

## Integrated practice map

| Practice | Existing owner / source of truth | AAPS integration | Guard |
|---|---|---|---|
| Story development, beat structure, screenplay | GENESIS episode screenplay + NAR-022 research | Narrative brief and screenplay artifact contracts | No automatic canon promotion |
| Storyboard, shot design, animatic | GENESIS storyboard / pilot artifacts; C12/C13/C14 only where provenance supports them | Shot/scene IDs, timing, camera, continuity and review links | Reconstructed cycle edges are not executable |
| Visual development and character continuity | GENESIS CHARACTER_BIBLE, VISUAL_BIBLE, model sheets | Versioned asset references and canon checks | PROPOSED assets never satisfy CANON requirements |
| Layout, camera, staging, acting, rigging, facial performance | Existing GENESIS scene/character assets; CA-019, ACT-020, FE-014 research | Capability routing and per-shot acceptance evidence | No invented donor engine; missing runtime remains GAP |
| World/environment continuity | WM-012 / WLD-023 research and existing scene/world artifacts | Stable IDs, state references, continuity validation | No second world database |
| Animation/motion | MO-013 research and existing animation assets | Shot-level motion requirements and review evidence | No claim of automated animation until a real backend is connected |
| FX, compositing, lighting | VFX-018 research and existing visual assets | Pass/element manifests and version lineage | Source-owned technical verdicts preserved |
| Audio, voice, music, SFX | GENESIS audio cue sheets, voice/music manifests; AU-015 research | Cue-to-shot alignment, stem manifests, loudness/QC evidence | Synthetic scratch voice != final cast approval |
| Editorial and montage | GENESIS timing/cue sheets and ED-016 research | Timeline manifest, duration/frame-rate checks, revision impact | No guessed duration; runtime derives from edit |
| Rendering and farm scheduling | RI-017 research; OpenCue/AYON candidates in PROD-024 | Replaceable render adapter contract | Do not build a duplicate scheduler |
| Generic dependency graph / critical path | COMMONS taskgraph SPEC-0011 via AAPS commons_taskgraph_adapter.py | Read-only graph analysis and impact planning | COMMONS remains graph-engine owner |
| Durable execution / retries / resume | POLYMATH OS runtime candidate | Adapter only after runtime, permission and idempotency audit | No second agent runtime in AAPS |
| Asset publishing, versioning, tracking | AYON candidate; existing GENESIS artifact manifests | Candidate adapter after API/license/deployment audit | No assumed AYON availability |
| Project gates and release acceptance | GENESIS G0-G7 + PRODUCTION_VALIDATOR.py | Read-only aggregation and evidence visibility | GENESIS remains verdict authority; human signoff is distinct |
| Evidence integrity and provenance | POLYMATH OS audit; AAPS evidence adapters | Fingerprints, source refs, immutable decision references | No second evidence ledger |
| Human approvals and communication consent | SINGULYAR intent/consent adapter | Reviewer-bound approval request envelope | Approval is bound to exact artifact hash/version; never grants transport or release authority by itself |
| Quality review and accessibility | GENESIS QA/review artifacts; AAPS quality coverage | Automated technical checks + separate human review records | Technical PASS is not artistic or editorial signoff |

## Production object contract

Every production work item must carry:
- stable `project_id`, `episode_id`, `scene_id`, `shot_id` where applicable;
- `work_item_id`, `owner_system`, `owner_capability`, `contract_version`;
- immutable input artifact references with content hashes;
- declared outputs, formats, frame rate, resolution, color/audio metadata where relevant;
- dependency IDs and source-owned gate prerequisites;
- acceptance checks, verifier identity/version, evidence references and timestamps;
- idempotency key, retry policy, timeout, resource/budget limits;
- approval requirement, reviewer role, exact artifact hash, decision and expiry;
- explicit lifecycle state: PROPOSED, READY, RUNNING, BLOCKED, FAILED, REVIEW, ACCEPTED, RELEASED.

## Execution policy

1. **Plan before dispatch:** validate input contracts and use COMMONS taskgraph for graph mathematics; no new DAG engine.
2. **Reuse before build:** select the source owner from the capability map. If no verified owner exists, record a gap; do not silently substitute.
3. **Isolate execution:** DCC/render/audio tools run behind replaceable adapters with declared permissions, resource budgets and output manifests.
4. **Durable operations:** retries are classified; non-idempotent external actions require idempotency keys or reconciliation before retry. Persist checkpoints and run history in the approved owner system.
5. **Event-driven impact:** upstream artifact changes invalidate only affected downstream outputs, based on declared dependencies and fingerprints.
6. **Parallelize safely:** independent tasks may run concurrently only after contract and resource checks.
7. **Fail closed:** missing, stale, conflicting or unavailable evidence yields BLOCKED/UNKNOWN, never PASS.
8. **Approval is immutable:** a human decision applies only to the exact artifact hash and version reviewed. Any material change requires renewed review.
9. **Quality is layered:** scientific/factual, child safety, story, visual canon, animation, audio, accessibility, technical master and release checks remain distinct.
10. **Release is a derived package:** master, captions, audio stems, thumbnails, shorts and metadata must trace to one approved edit/version.

## Readiness boundary

This contract integrates existing verified mechanisms and defines the runtime interface. It does **not** claim that all external execution backends are connected. In particular, rendering farm, DCC automation, full character animation, final voice recording and AYON/OpenCue/Temporal adapters require source-owner/API/license/runtime verification and CI-backed adapter implementation before they can be marked ACTIVE.

## Acceptance criteria for an ACTIVE integration

- source owner and immutable source reference identified;
- API/schema and version pinned;
- adapter has positive, negative, permission and failure-path tests;
- provenance and source verdict are preserved;
- idempotency/retry behavior documented;
- CI test passes;
- no writes outside the declared owner boundary;
- rollback/deactivation path documented;
- human approval boundary demonstrated where required.

## Canonical references

- `AAPS/README.md`
- `AAPS/architecture/ecosystem_capability_reuse_map.v0.1.0.json`
- `AAPS/architecture/production_dependency_graph.v0.1.0.json`
- `AAPS/architecture/quality_capability_coverage.v0.1.0.json`
- `AAPS/integrations/commons_taskgraph_adapter.py`
- `AAPS/integrations/genesis/read_only_adapter.py`
- `AAPS/integrations/singulyar_intent_adapter.py`
- `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`
- `GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py`
- `AAPS/research/PROD-024_production_intelligence_autonomous_pipeline_orchestration.md`
