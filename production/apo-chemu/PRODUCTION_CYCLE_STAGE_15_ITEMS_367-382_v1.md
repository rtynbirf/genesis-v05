# PRODUCTION CYCLE — STAGE 15
## Previsualization (Previs) — Items 367–382
**Version:** 1.0  
**Status:** Draft specification for review  
**Repository:** `rtynbirf/genesis-v05`  
**Upstream:** Stage 14 — Animatic & Preliminary Editing (items 346–366)  
**AAPS relationship:** Operationalizes approved C14 outputs; does not replace or redefine C12, C13, C14, C16, C17, I74 or I75.

---

## 1. Purpose and operating boundary

Stage 15 converts an approved animatic into a low-cost, spatially explicit, camera-aware previs representation. It tests whether staging, scale, movement, camera behavior, shot transitions and difficult production decisions are feasible and readable before final asset production.

Previs is a decision and risk-reduction environment, not final animation, final modeling, final lighting or a substitute for the approved storyboard/animatic. Proxy quality must remain intentionally fit-for-purpose: sufficient to evaluate blocking, geography, camera, timing and continuity, without spending production resources on polish that does not answer a previs question.

**Canonical input gate:** an APPROVED Animatic Package from Stage 14, with immutable snapshot/hash, source manifest, frame rate/timebase, sequence and shot IDs, timing, camera/composition references, and known limitations. A provisional animatic may be used for clearly labeled exploration only; it cannot pass Stage 15 approval or authorize downstream canonical handoff.

**Technology principle:** a shared production core with technology adapters. The same shot/scene contracts apply to 2D, 3D and hybrid workflows; each adapter declares its own coordinate, camera, asset, timing and validation semantics. A 2D workflow must not be forced to fabricate 3D data, and a 3D workflow must not silently discard 2D layout intent.

## 2. Inputs

### Required
- Approved Animatic Package snapshot/hash and handoff manifest from Stage 14.
- Approved Storyboard Package and source script revision references.
- Composition Blueprint and Camera Package references from upstream stages.
- Visual Bible (C17), Character Identity Package (I74), Style Identity Package (I75), and applicable environment/location references.
- Sequence, scene, shot, panel, beat and cue IDs with traceable relationships.
- Declared frame rate/timebase, frame dimensions/aspect ratio, units, coordinate convention and color-management context where applicable.
- Known production constraints: target platform/framing, safe areas, shot duration, restricted camera moves, accessibility/readability constraints and unresolved issues.

### Optional
- Existing approved proxy assets or reusable layout scenes.
- Approved motion/reference capture, previs reference footage or technical tests with provenance and rights status.
- Approved audio guide tracks from Stage 14 for timing reference.
- Tool-specific project templates and pipeline adapters.

Missing mandatory upstream approval, broken IDs, unknown timebase or absent source hashes block canonical work.

## 3. Outputs and artifacts

1. **Previs Scene Package** — versioned scene/layout files and a manifest.
2. **Proxy Asset Register** — temporary character, prop and environment proxies with source, identity mapping and status.
3. **Previs Camera Package** — shot cameras, camera parameters, framing and movement curves.
4. **Blocking & Motion Package** — coarse action blocks, paths, interactions and timing.
5. **Spatial Continuity Report** — geography, scale, screen direction, entrances/exits and cross-shot consistency.
6. **Shot Transition Report** — cut/transition checks and continuity evidence.
7. **Staging Feasibility Report** — difficult staging decisions, risks, alternatives and decisions.
8. **Previs Review Build** — reviewable sequence export with technical metadata and checksum.
9. **Feedback & Revision Register** — review comments, decisions, owners, changes and regression evidence.
10. **Approved Previs Package** — immutable snapshot, manifest, reports and human approval record.
11. **Handoff Manifest for Stage 16** — approved previs references, limitations and dependencies.

Every artifact carries stable IDs, version, status, owner, timestamps, provenance and content hash where applicable. A placeholder is never represented as a final asset.

## 4. Dependencies and ownership

- **Stage 14 / C14:** authoritative approved animatic timing, sequence order and editorial intent.
- **C12 Composition Design:** approved composition intent and focal hierarchy.
- **C13 Camera Design:** camera language and approved camera constraints.
- **C17 Visual Bible:** canonical visual reference and scene/asset continuity.
- **I74 Character Identity:** immutable Character IDs and required identity features.
- **I75 Style Identity:** canonical style constraints and permitted variation.
- **Stage 16:** receives the approved Previs Package as a planning/reference input; voice preparation remains a separate stage and is not performed here.
- **C16 Visual Generation:** may supply approved visual assets only through its own gates; Stage 15 proxy creation does not bypass C16 identity/style validation.

**Ownership:** Previs/Layout Lead owns scene assembly and technical integrity; Director owns staging and creative approval; Camera/Layout Lead owns camera decisions; Animation Lead validates action feasibility; Pipeline/Technical Director owns adapter/schema validation. The named human approver and delegated authority must be configured per project. Automated checks may block or flag, but may not approve creative canon.

## 5. Main operations — exact source mapping

Each numbered operation below preserves the exact source-list position and produces inspectable evidence.

### 367. Создание грубой трёхмерной или двухмерной модели сцен.
**Goal:** establish a low-cost spatial/layout representation for every in-scope scene.  
**Operations:** select the declared 2D, 3D or hybrid adapter; create scene and shot containers; set units, axes, frame rate and frame dimensions; block only geometry needed for scale, staging, occlusion and camera tests; link source scene/shot IDs and approved animatic timing. Record simplifications and omitted details.  
**Output:** Scene Blockout Set + Scene Setup Manifest.  
**Acceptance:** every in-scope scene has a valid blockout or justified N/A; units, coordinate convention and timebase are explicit; no unapproved final-detail work is introduced.

### 368. Размещение временных персонажей.
**Goal:** place proxy characters to test composition, scale, staging and action readability.  
**Operations:** instantiate proxy representations mapped to immutable Character IDs; preserve required identity silhouette/scale cues where relevant without claiming final character approval; record proxy dimensions, origin/pivot, facing and placement; distinguish stand-ins from approved production assets.  
**Output:** Character Proxy Layout + Proxy-to-Character Mapping.  
**Acceptance:** every proxy maps to a known Character ID or is marked UNKNOWN/BLOCKED; no proxy is mistaken for a final asset; scale and placement are reviewable.

### 369. Размещение временного реквизита.
**Goal:** represent props that affect action, contact, staging, scale or continuity.  
**Operations:** place proxy props with stable Prop IDs; record dimensions, pivot, orientation, interaction/contact points and ownership; track held, carried, transferred, dropped and resting states when relevant; reference the approved prop register where available.  
**Output:** Prop Proxy Layout + Prop State Map.  
**Acceptance:** action-critical props are present and traceable; state changes are explainable across shots; missing critical props block affected shots.

### 370. Размещение временного окружения.
**Goal:** establish the spatial context required to test geography, camera and movement.  
**Operations:** block walls, floors, openings, terrain, major landmarks, obstacles and relevant depth layers; preserve navigable paths and scene boundaries; link environment/location IDs and Visual Bible references; record intentionally omitted set dressing.  
**Output:** Environment Blockout + Location/Environment Mapping.  
**Acceptance:** entrances, exits, obstacles and action-critical landmarks are represented; layout does not contradict approved environment canon; proxy omissions are documented.

### 371. Создание предварительных камер.
**Goal:** create shot cameras that translate approved camera intent into testable previs views.  
**Operations:** create one camera record per required shot/view; bind shot IDs and Camera Package references; set projection, lens/FOV or 2D framing model, transform, target/focus behavior and clipping/framing parameters as supported by the adapter; preserve camera naming and versioning.  
**Output:** Previs Camera Set + Camera Metadata.  
**Acceptance:** every shot has its required camera or an explicit static/layout-view exception; camera parameters are interpretable and traceable to C13; no silent replacement of approved intent.

### 372. Проверка ракурсов.
**Goal:** validate that chosen viewpoints communicate action, geography and dramatic emphasis.  
**Operations:** inspect shot views against Composition Blueprint and Camera Package; test subject visibility, occlusion, headroom, eyelines, screen direction, foreground obstruction and readability at target display size; capture alternatives for unresolved views.  
**Output:** Angle & Framing Review.  
**Acceptance:** each critical view has evidence and PASS/FAIL/NEEDS_REVISION; composition conflicts are linked to shot IDs and routed to the responsible owner.

### 373. Проверка масштаба пространства.
**Goal:** verify that scene dimensions and relative scales support believable, understandable action.  
**Operations:** validate character-to-prop and character-to-environment scale; check distances, clearances, reach, travel time and camera perspective; use declared project units; flag stylized/non-realistic scale choices as intentional rather than defects.  
**Output:** Spatial Scale Report.  
**Acceptance:** critical dimensions and scale relationships have explicit references or approved stylized rationale; impossible clearances and unexplained scale discontinuities are resolved or block the affected shots.

### 374. Проверка траекторий движения.
**Goal:** confirm that character and prop paths are physically/stylistically feasible and readable.  
**Operations:** block start/end positions and path curves; check collisions, obstacles, acceleration/deceleration, travel distance versus available frames, entrances/exits and screen direction; compare motion timing with approved animatic; mark intentional off-screen movement.  
**Output:** Motion Path Review + Path Data.  
**Acceptance:** all action-critical paths are traceable, fit available timing or have a change request, and contain no unexplained collisions or spatial jumps.

### 375. Проверка взаимодействий персонажей.
**Goal:** test staging and contact relationships between characters and relevant props.  
**Operations:** evaluate relative positions, facing, eye-lines, reach, contact points, handoffs, overlap, personal-space readability and order of actions; use proxy rigs or 2D markers as appropriate; distinguish physical contact requirements from implied/non-contact acting.  
**Output:** Interaction Blocking Report.  
**Acceptance:** cause/effect and contact intent are readable; ambiguous or impossible interactions have shot-specific findings and assigned owners.

### 376. Проверка движения камеры.
**Goal:** validate camera moves for readability, continuity and technical feasibility.  
**Operations:** preview pans, tilts, tracks, dollies, cranes, handheld-style motion or 2D virtual-camera moves as specified; check acceleration, easing, path clearance, subject tracking, horizon/axis behavior, motion-induced occlusion and cut compatibility; preserve approved camera intent.  
**Output:** Camera Motion Review + Camera Curves.  
**Acceptance:** camera moves are reproducible and do not create unintended collisions, disorientation or loss of critical action; deviations from C13 require an approved change.

### 377. Проверка сложных постановочных решений.
**Goal:** de-risk shots or sequences with unusual staging, choreography, scale, camera or interaction demands.  
**Operations:** identify high-risk shots; create minimal alternative blockings; compare readability, continuity, timing, technical cost and downstream impact; run focused tests for occlusion, multi-character interaction, complex crossings, moving props or constrained spaces; document chosen solution and rejected alternatives.  
**Output:** Staging Risk Register + Alternative Test Evidence.  
**Acceptance:** every high-risk item has an owner, risk rating, evidence, decision and disposition; unresolved critical risk blocks approval.

### 378. Проверка переходов между шотами.
**Goal:** verify spatial, directional and temporal continuity across adjacent shots.  
**Operations:** review cuts and transitions in sequence order; compare screen direction, axis, eyelines, character/prop states, entrances/exits, camera motion vectors, geography and timing; test match-on-action and intentional discontinuities; cross-reference Stage 14 edit decisions.  
**Output:** Shot Transition & Continuity Report.  
**Acceptance:** every adjacent transition is PASS, intentional-with-rationale or OPEN/BLOCKED; unexplained axis flips, state jumps and geography contradictions are resolved or escalated.

### 379. Создание предварительных анимационных блоков.
**Goal:** produce coarse motion sufficient to evaluate timing, staging and action beats.  
**Operations:** create stepped/blocked poses, simple 2D keys or proxy motion; use approved animatic frame ranges and action beats; include only motion needed to test staging and camera; label interpolation/placeholder behavior; avoid polish, secondary animation, simulation and final performance claims.  
**Output:** Blocking Animation Pass + Motion Notes.  
**Acceptance:** all required action beats are represented at the correct shot/frame ranges; timing is traceable to Stage 14; proxy motion is clearly labeled and reviewable.

### 380. Проверка пространственной непрерывности.
**Goal:** confirm that the scene geography and state remain coherent through the previs sequence.  
**Operations:** compare scene layouts and shot states; validate entrances/exits, relative positions, travel paths, prop state, character facing, screen direction, camera axis and environment landmarks; run shot-to-shot continuity checks and regression after revisions.  
**Output:** Spatial Continuity Report + Regression Evidence.  
**Acceptance:** no unexplained spatial/state discontinuities remain; intentional cheats are documented with rationale and are consistent for the intended audience/viewing context.

### 381. Создание Previs Package.
**Goal:** assemble a complete, reproducible and reviewable previs deliverable.  
**Operations:** package scene/layout files, proxies, camera set, blocking pass, timing, review export, manifests, adapter/tool versions, reports, open issues, upstream hashes and checksums; validate paths and dependencies; generate immutable snapshot; verify package can be reopened/rebuilt on a clean environment or documented equivalent.  
**Output:** Previs Package Candidate + Validation Report.  
**Acceptance:** package is complete, self-describing, versioned and reproducible; all references resolve; media and project hashes match; limitations and non-final assets are explicit.

### 382. Утверждение предварительной визуализации.
**Goal:** obtain formal human approval of a specific Previs Package snapshot.  
**Operations:** conduct director/layout/camera/animation and production review as defined by the approval matrix; review sequence playback and evidence; disposition every blocking issue; record verdict, scope, reviewers, roles, timestamp, snapshot hash, upstream hashes, rationale and conditions; freeze the approved snapshot.  
**Output:** Approved Previs Package + Approval Record + Stage 16 Handoff Manifest.  
**Acceptance:** only explicit APPROVED by authorized human roles opens canonical handoff; NEEDS_REVISION, REJECTED, missing evidence or stale hashes fail closed. Approval applies only to the exact snapshot hash reviewed.

## 6. Machine-readable contract

Minimum logical entities (implementation may use JSON, USD metadata, scene-native files or a validated hybrid package; the contract remains technology-neutral):

- `previs_package`: package_id, schema_version, package_version, status, owner, scope, created_at, snapshot_hash, upstream_hashes, adapter_id, adapter_version.
- `scene`: scene_id, source_scene_id, location_id, units, coordinate_system, frame_rate, timebase, frame_dimensions, aspect_ratio, environment_ref, shot_ids.
- `shot`: shot_id, sequence_id, scene_id, source_animatic_shot_id, panel_refs, frame_in, frame_out, duration_frames, camera_id, staging_status.
- `proxy_asset`: proxy_id, proxy_type(character/prop/environment), source_entity_id, asset_uri, asset_hash, dimensions, pivot, transform, proxy_status, identity_constraints, provenance.
- `camera`: camera_id, shot_id, projection, transform, lens_or_fov, framing, focus_target, movement_curve_ref, source_camera_package_ref, version.
- `motion_block`: block_id, shot_id, entity_refs, frame_range, pose_or_path_refs, action_beat_refs, timing_source, blocking_status.
- `interaction`: interaction_id, shot_id, participants, prop_refs, contact_points, start_state, end_state, evidence_refs.
- `continuity_check`: check_id, from_shot_id, to_shot_id, dimension, method, evidence_refs, verdict, issue_refs.
- `review_issue`: issue_id, shot_or_scene_refs, category, severity, description, owner, disposition, change_refs.
- `approval`: verdict, reviewer_ids, roles, timestamp, scope, snapshot_hash, upstream_hashes, rationale, conditions.
- `provenance`: author, tool/model and version, adapter, source refs, license/rights refs, edit history, checksums.

Schema validation MUST reject duplicate IDs, broken references, invalid frame ranges, incompatible timebases, missing coordinate/unit declarations where required, unresolved required proxies, stale upstream hashes, invalid asset statuses, missing provenance, orphan shots/cameras, invalid approval roles and checksum mismatches. Tool-specific data is retained in adapter namespaces; core fields must not be overloaded with vendor-specific meanings.

## 7. Gates and Definition of Done

| Gate | Items | Required evidence |
|---|---:|---|
| G367 | 367 | Scene blockouts, adapter declaration, units/timebase and source mapping |
| G368–370 | 368–370 | Character/prop/environment proxy layouts and ID mappings |
| G371–372 | 371–372 | Shot cameras, camera metadata and angle/framing review |
| G373–375 | 373–375 | Scale, motion-path and character-interaction reports |
| G376–378 | 376–378 | Camera-motion tests, staging risk decisions and transition continuity |
| G379–380 | 379–380 | Blocking pass and spatial continuity/regression evidence |
| G381 | 381 | Complete validated Previs Package candidate and reproducibility evidence |
| G382 | 382 | Immutable snapshot and authorized human approval |

Gate verdicts: PASS / FAIL / BLOCKED / PROVISIONAL. Every gate records evidence references, method, baseline/tolerance where measurable, reviewer, timestamp and verdict. PROVISIONAL evidence is never treated as approval.

**Definition of Done**
- All 16 source positions 367–382 are individually implemented or marked N/A with rationale and approver.
- Every scene/shot maps to the approved Stage 14 Animatic Package and upstream storyboard/composition/camera references.
- 2D/3D/hybrid adapter semantics, units, coordinate convention and timebase are explicit.
- All temporary characters, props and environments are labeled as proxies and traceable to entity IDs.
- Camera, scale, path, interaction, camera-motion, staging-risk and transition checks have evidence.
- Blocking animation covers required action beats and respects approved timing or has an approved change request.
- Spatial continuity issues are closed or explicitly accepted by the authorized director with rationale.
- Package opens/rebuilds, dependencies resolve and checksums match.
- Feedback and revision history are complete; regression checks pass after the final change.
- Immutable Previs snapshot and approval record match exact hashes.
- Only APPROVED package can pass handoff; no specification-only artifact is represented as generated media.

## 8. Change management, restart and escalation

- **Animatic or script change:** invalidate affected shot timing and beats; rerun dependent blocking, camera and continuity checks; require refreshed upstream approval/hash.
- **Composition or camera change:** perform impact analysis for framing, staging, camera paths and adjacent-shot continuity; route approval to C12/C13 owners as applicable.
- **Character/style/environment identity change:** refresh affected proxy mappings and revalidate all shots using impacted entities against I74/I75/C17.
- **Proxy geometry change:** rerun scale, contact, collision, camera occlusion and continuity checks within the proven impact scope.
- **Shot order or transition change:** rerun all affected transition and sequence continuity checks; update Stage 14 through a formal Change Request if editorial canon changes.
- **Tool/adapter version change:** record version and compatibility; rebuild affected artifacts and rerun schema, playback and regression validation.
- **Repeated unresolved issue, conflicting creative feedback or iteration-budget breach:** escalate to Director/Change Board. Automation may recommend options but must not silently choose creative canon.
- Preserve immutable prior snapshots; never overwrite an approved package in place.

## 9. Handoff to Stage 16 — Dialogue & Voice Preparation

Transfer:
- approved Previs Package snapshot/hash and manifest;
- sequence/scene/shot IDs, frame ranges, timing and current animatic references;
- approved camera, staging, blocking and interaction references;
- character IDs and relevant identity/style/environment constraints;
- review export and playback/technical validation evidence;
- unresolved issues, intentional cheats, limitations and change history;
- current script revision and dialogue cue references from upstream packages.

Stage 16 owns voice-role planning, casting, pronunciation, final dialogue/recording scripts and recording preparation. Previs must not fabricate final dialogue performances or audio approvals. If dialogue changes later alter timing or blocking, the impact must be routed back through the appropriate editorial/previs change process.

## 10. Exact source-list mapping

| No. | Exact source wording |
|---:|---|
| 367 | Создание грубой трёхмерной или двухмерной модели сцен. |
| 368 | Размещение временных персонажей. |
| 369 | Размещение временного реквизита. |
| 370 | Размещение временного окружения. |
| 371 | Создание предварительных камер. |
| 372 | Проверка ракурсов. |
| 373 | Проверка масштаба пространства. |
| 374 | Проверка траекторий движения. |
| 375 | Проверка взаимодействий персонажей. |
| 376 | Проверка движения камеры. |
| 377 | Проверка сложных постановочных решений. |
| 378 | Проверка переходов между шотами. |
| 379 | Создание предварительных анимационных блоков. |
| 380 | Проверка пространственной непрерывности. |
| 381 | Создание Previs Package. |
| 382 | Утверждение предварительной визуализации. |

---

## 11. Architecture decisions and explicit non-goals

1. Previs is a shared core with 2D/3D/hybrid adapters, not three disconnected pipelines.
2. The approved animatic remains the timing/editorial authority unless a controlled change is approved.
3. Proxy assets are disposable planning representations and do not become canonical character, prop or environment assets.
4. Stage 15 tests feasibility and continuity; it does not perform final animation, final modeling, look development, simulation, rendering or voice production.
5. C12 composition, C13 camera, C14 storyboard/animatic, C16 visual generation, C17 Visual Bible, I74 and I75 retain their existing ownership and approval boundaries.
6. A numbered checklist is a traceability layer, not a substitute for the dependency graph, machine-readable contracts, QC rules and technology adapters.
7. This specification defines required work and acceptance evidence. It does not claim that previs scenes, proxy assets, camera files, animation blocks, review exports or human approvals already exist.

**Implementation status:** specification only. Actual Previs Package creation and approval require real project artifacts, validation runs and authorized human review.
