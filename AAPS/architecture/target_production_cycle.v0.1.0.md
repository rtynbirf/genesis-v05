# AAPS Emergent Production Architecture — Target Blueprint v0.1.0

**Blueprint ID:** `AAPS-TARGET-PRODUCTION-CYCLE-001`  
**Status:** `PROPOSED_TARGET_MODEL` — design baseline for evaluation and pilot, not an approved runtime or canonical Master Cycle Registry.  
**Date:** 2026-12-18  
**Owner:** Project owner retains all creative, policy, budget and release approvals.  
**Authority:** `canonical=false`, `execution_authority=false`, `production_write_authority=false`.

## 1. Executive decision

The 1,585-item source inventory is retained as a complete coverage catalogue. It is not treated as a universal linear checklist and is not deleted, renumbered or compressed. The target production system is built as an **emergent capability graph**: multiple creative, technical, operational and experience centers coordinate through versioned artifacts, declared capabilities, constraints and evidence. It has no mandatory universal sequence and no privileged single center.

The target is not a copy of Pixar, Blender Studio, Netflix Animation, Ghibli, ILM or any other studio. These organizations are not our authorities, standards or orientation. Their public materials, where relevant, are merely optional research inputs to test; our architecture is derived from our own objectives, supplied inventory, all captured critiques and alternatives, and existing GENESIS/AAPS mechanisms.

### The core operating principle

**A production stage is complete only when its required artifacts exist, their lineage is known, their checks have evidence, the authorized reviewer has decided, and downstream consumers have received the exact approved versions.** A started job, generated image, successful render or green automated check is not by itself an approval.

### What changes in the design

1. **From a flat list to a three-level catalogue:** production domains → processes/stages → atomic operations and checks. Existing 1–1,585 positions remain as immutable source locators; stable IDs are added as aliases, not as destructive renumbering.
2. **From one mandatory checklist to production profiles:** CORE / STANDARD / FULL plus format- and technology-specific modules.
3. **From a presumed production spine to an emergent capability graph:** the system composes temporary routes for each objective; story, visual identity, world/assets, performance, time, sound, audience experience, technology, rights and delivery can each become coordinating centers when the task requires them.
4. **From vague gates to evidence-backed decisions:** hard gates protect irreversible/high-risk transitions; soft gates permit bounded prototyping with explicit readiness levels.
5. **From duplicated QC text to a single check catalogue:** one canonical definition per check, referenced from stages, shots and gates.
6. **From informal iteration to managed loops:** iteration budgets, stop/escalation rules, root-cause records and impact-based regression.
7. **From end-only administration to a continuous control plane:** rights, AI provenance, budget, schedule, risk, workload, security, accessibility, localization, versions and data integrity operate from project start through archive.
8. **From "AI automation" as a slogan to bounded autonomy:** specialized workers can propose, produce and validate within declared contracts; creative canon, rights, safety, science/pedagogy and release decisions remain with authorized humans.

## 2. Source inventory and non-destructive reconciliation

### 2.1 Preserved base

The supplied `ПРОИЗВОДСТВО.txt` contains 71 stages, 1,585 numbered positions, 25 cross-cutting processes (1561–1585) and 16 gates (G01–G16). Its complete text is preserved at [`AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt`](../source/PRODUCTION_INVENTORY_SOURCE_v1.txt); the original line order and item numbering remain the source inventory.

| Source region | Original coverage | Target treatment |
|---|---|---|
| Part I, stages 1–17 | Development, story, visual direction, storyboard, animatic, previs, early sound | P00–P02; story/editorial loops and early rights/budget work |
| Part II, stages 18–26 | Assets, models, materials, rigs, environments, scene assembly | P03; asset readiness is per asset/shot, not one global freeze |
| Part III, stages 27–39 | Layout, acting, blocking, character animation, FX, lighting, render | P04; shot-based parallel production and proof-of-capability |
| Part IV, stages 40–48 | Compositing, image finishing, edit, dialogue, music, mix, titles, assembly | P05; picture lock precedes final grade/conform; sound has three recording windows |
| Part V, stages 49–56 | Art/technical/audio/QC, continuity, audience/platform requirements, fixes, acceptance | P06; central QA catalogue, audience tests and regression |
| Part VI, stages 57–64 | Mastering, localization, marketing, publication, analytics, archive, improvement | P07; accessibility/localization are prepared upstream; lifecycle continues after release |
| Part VII, stages 65–68 | 2D, stop-motion, hybrid and VFX production branches | P08 selectable technology modules |
| Part VII, stages 69–71 | Technical support, production/communications management, IP/legal | P09 continuous control plane and project governance |
| Part VIII, 1561–1585 | 25 continuous management processes | Cross-domain capabilities active wherever relevant; not confined to P09 |
| Part IX, G01–G16 | Production gates | Gate framework in §8; exact source gate identities retained |
| Parts X–XI | Principles and references | Research/evidence register; factual claims revalidated before being used as rules |

The source's numbered list is not flattened or replaced by this grouping. The mapping is a navigation layer only.

### 2.2 Stage-by-stage source crosswalk

Every source stage is listed individually and mapped to a descriptive production domain. P00–P09 are navigation labels, not chronological domains, a mandatory route or new cycle IDs. Stage titles below are extracted from the preserved source snapshot; this table is a navigation map, not a rewrite of the source.

| Source stage | Original title | Target domain |
|---:|---|---|
| 1 | Формирование проекта и производственной стратегии | P00 |
| 2 | Исследование и сбор исходного материала | P01 |
| 3 | Разработка идеи и концепции | P01 |
| 4 | Разработка истории и драматургии | P01 |
| 5 | Сценарная разработка | P01 |
| 6 | Декомпозиция сценария и производственная аналитика | P01 |
| 7 | Режиссёрская концепция и визуальный язык | P02 |
| 8 | Разработка персонажей | P02 |
| 9 | Разработка окружения, локаций и реквизита | P02 |
| 10 | Разработка художественного стиля | P02 |
| 11 | Разработка композиции и визуальной постановки | P02 |
| 12 | Разработка камеры и кинематографии | P02 |
| 13 | Разработка раскадровки | P02 |
| 14 | Аниматик и предварительный монтаж | P02 |
| 15 | Предварительная визуализация — Previsualization | P02 |
| 16 | Подготовка диалогов и голосов | P02 |
| 17 | Финальная подготовка звуковой основы | P02 |
| 18 | Создание производственных ассетов | P03 |
| 19 | Моделирование персонажей и объектов (3D) | P03 |
| 20 | Моделирование для 2D и традиционной анимации | P03 |
| 21 | Ретопология, UV и подготовка геометрии | P03 |
| 22 | Материалы, текстуры и Shading | P03 |
| 23 | Риггинг персонажей и объектов | P03 |
| 24 | Создание окружения и декораций | P03 |
| 25 | Подготовка персонажей к анимации | P03 |
| 26 | Сборка производственных сцен | P03 |
| 27 | Layout и постановка шотов | P04 |
| 28 | Анимационная режиссура и Acting Reference | P04 |
| 29 | Блокинг анимации | P04 |
| 30 | Основная анимация персонажей | P04 |
| 31 | Лицевая анимация и Lip Sync | P04 |
| 32 | Взаимодействие персонажей | P04 |
| 33 | Специальные виды анимации | P04 |
| 34 | Вторичная анимация | P04 |
| 35 | Доработка и полировка анимации | P04 |
| 36 | Эффекты и симуляции | P04 |
| 37 | Освещение | P04 |
| 38 | Rendering Preparation | P04 |
| 39 | Финальный рендеринг | P04 |
| 40 | Compositing | P05 |
| 41 | Постпроизводственная обработка изображения | P05 |
| 42 | Монтаж изображения | P05 |
| 43 | Звуковое производство | P05 |
| 44 | Музыкальное производство | P05 |
| 45 | Финальная работа с диалогами | P05 |
| 46 | Финальное сведение звука | P05 |
| 47 | Субтитры, титры и экранная графика | P05 |
| 48 | Финальная сборка изображения и звука | P05 |
| 49 | Художественный контроль качества | P06 |
| 50 | Технический контроль качества изображения | P06 |
| 51 | Технический контроль звука | P06 |
| 52 | Автоматизированное тестирование | P06 |
| 53 | Проверка непрерывности и согласованности | P06 |
| 54 | Проверка соответствия требованиям аудитории и платформы | P06 |
| 55 | Исправление обнаруженных ошибок | P06 |
| 56 | Финальная художественная и техническая приёмка | P06 |
| 57 | Финальное кодирование и мастеринг видео | P07 |
| 58 | Локализация и адаптация | P07 |
| 59 | Создание рекламных и презентационных материалов | P07 |
| 60 | Подготовка к публикации | P07 |
| 61 | Публикация и распространение | P07 |
| 62 | Мониторинг и аналитика | P07 |
| 63 | Архивирование и сохранение проекта | P07 |
| 64 | Анализ производства и совершенствование системы | P07 |
| 65 | Специализированное производство традиционной 2D-анимации | P08 |
| 66 | Специализированное производство Stop-Motion | P08 |
| 67 | Специализированная технология гибридной анимации | P08 |
| 68 | Разработка и производство визуальных эффектов | P08 |
| 69 | Техническое сопровождение производства | P09 |
| 70 | Управление производством и коммуникациями | P09 |
| 71 | Управление интеллектуальной собственностью и юридическая подготовка | P09 |

### 2.3 Every critique and alternative remains in scope

The full post-list review is preserved in [AAPS-SOURCE-REVIEW-001](../research/AAPS-SOURCE-REVIEW-001_production_list_critique_alternatives_decision_input.md). Its enumerated critique/recommendation occurrences are indexed separately in [review_candidate_register.v0.1.0.jsonl](../research/review_candidate_register.v0.1.0.jsonl): 215 line-level units (72 numbered and 143 bulleted), all CAPTURED_NOT_ASSESSED. This is not yet a semantic atomization of compound prose; that assessment remains open. No captured item is silently rejected. The following table maps recommendation families to places where our current architecture can examine them. **Presence in the blueprint is not proof of adoption of the reviewer's recommendation:** each item must be assessed against our own objective, source evidence, existing mechanisms and pilot outcomes.

| Source review area | Where our architecture examines it | Current disposition |
|---|---|---|
| Stable IDs, role ownership, duplicated QC, iteration budgets, Part VII/VIII overlap | Source registry, capability/authority model, verification mesh, dynamic controls | Candidate family retained. Provenance IDs are our traceability decision; applicability and operational design remain separately assessed. |
| Finance, test screenings, AI governance, rights contracts, editorial hub, episodic mode, accessibility, technical specs, risk register, security | Route constraints, capability graph, outcome metrics and project-specific controls | Candidate family retained. No universal central hub or fixed department design is accepted; each capability is selected by objective and risk. |
| Pixar/Disney naming, Elio date, voice-order and Ghibli practice claims | Research/evidence register | Claims require independent verification; studio reputation does not establish truth or policy. |
| Real-time/virtual production, AI provenance, community co-creation, anti-crunch | Capability registry and candidate-route space | Alternatives remain available; applicability and value are unassessed until a relevant project or bounded experiment tests them. |
| Artifact-centric architecture, state machine, RACI, soft gates, ARL 1–5, failure modes, QC audit | Artifact/state fabric, human authority routing and verification mesh | Our architecture uses explicit artifact and evidence contracts for its own reasons; the review's particular implementation details and thresholds are not automatically adopted. |
| Dailies, picture-lock-before-grade, ADR, animated-shot acceptance, rights clearance, regression | Candidate route graph and artifact dependency contracts | Preserved as candidate practices. Timing and mandatory status depend on the actual production mode and evidence. |
| Core/Standard/Full, format matrix, mocap, VFX, conform, DCP/HDR/SDR, source bibliography | Route options, capability modules and delivery constraints | Preserved as alternatives; no project is forced to use every option or a single profile taxonomy. |

A proposal may be selected, transformed, combined, tested, deferred or rejected by our own evidence-backed decision. Every disposition must retain the original wording, source location, rationale, owner, evidence and reopening condition. **No proposal disappears merely because it is not part of the first pilot.**

## 3. System architecture: five connected layers

### L1 — Project and creative intent

Owns the brief, audience, format, creative promise, narrative facts, style/character canon, budget envelope, risk appetite and delivery obligations.

### L2 — Production graph and work orchestration

Represents projects, sequences, scenes, shots, assets, work items, dependencies, state transitions, schedules, resource budgets and approvals. The graph describes what may proceed; it does not decide whether a creative result is good.

### L3 — Specialist production domains

Story/narrative, composition, camera, storyboard/animatic, asset creation, layout, animation, face/lip sync, simulation, VFX, lighting, rendering, compositing, editorial, dialogue, music, sound, localization, delivery.

### L4 — Evidence, quality and approval

A single check catalogue; stage/shot/gate applicability; validation evidence; review notes; failure modes; regression impact; immutable approval records. Source-owned validators and gates remain authoritative.

### L5 — Continuous control plane

Identity, style, Visual Bible, asset/version management, editorial continuity, rights/consent, AI provenance, security, cost, schedule, capacity, workload, risk, backups, data integrity, knowledge, change, feedback, reporting and post-release maintenance.

The layers share IDs and contracts. They do not duplicate each other's authority.

## 4. Target end-to-end production cycle

The cycle is **dependency-driven, not a rigid waterfall**. Phases have a primary order, but independent branches can run in parallel when their inputs are ready and their approvals explicitly permit it.

| Phase | Purpose and work | Main outputs | Entry/exit logic |
|---|---|---|---|
| P00 — Mandate, portfolio and feasibility | Define purpose, audience, format, platform, duration, delivery profile, production mode, team, budget envelope, rights constraints, risks and success measures. Select CORE/STANDARD/FULL. | Project Brief, Audience & Platform Profile, Production Profile, Initial Budget/Schedule, Risk Register, Rights Intake | No production spend beyond discovery/prototype until scope and owner are recorded. |
| P01 — Research, concept and story | Research facts and references; concept; premise; characters' dramatic functions; world rules; outline; screenplay; educational/science review where applicable. | Research Dossier, Source Register, Concept Package, Story/Script Package, Fact & Pedagogy Record | Story is reviewed as a whole; unresolved high-impact facts/rights are visible, not hidden. |
| P02 — Creative pre-production | Direction, visual development, character/environment/style, composition, camera, storyboard, animatic, previs, scratch dialogue, temp sound/music. Keep editorial sequence alive from first animatic onward. | Direction Package, I74/I75 inputs, Composition Blueprint (C12), Camera Package (C13), Storyboard/Animatic (C14), Editorial Timeline, Shot List | Story and animatic decisions are reviewed in context. Audience test at animatic stage before expensive production. |
| P03 — Asset and technical readiness | Build/validate assets, models, materials, rigs, environments, props, shot templates, scene assembly, color pipeline, render tests, tool/model qualification and a representative technical proof shot. | Asset Packages, Rig Validation, Scene Packages, Pipeline Config, Technical Proof-of-Capability Report, Cost/Render Benchmark | Assets advance individually through readiness levels. A representative end-to-end shot proves the selected style, rig, interaction, sound and render route before scaling. |
| P04 — Shot production | Layout, blocking, acting, body animation, facial animation/lip sync, character interaction, secondary motion, FX/simulation, lighting, rendering. Work is organized by shot with explicit turnovers and dependencies. | Approved Layout, Blocking, Animation, FX, Lighting and Render Packages; Shot QC Evidence | Dailies/review and editorial integration continue throughout. No shot is considered fully animated merely because a storyboard card or static generated frame exists. |
| P05 — Editorial and finishing | Continuously assemble current shot versions; manage retakes; picture edit; conform; picture lock; final compositing/grade; dialogue finalization/ADR; music, Foley, sound design, stems, mix, titles and graphics. | Editorial Timeline, Picture Lock, Conform Package, Color Master, Dialogue/ADR, Music/SFX Stems, Final Mix | Final grade/conform is performed against the locked picture version. Changes after lock trigger change-impact and regression checks. |
| P06 — Quality, audience and acceptance | Artistic review; technical image/audio QC; continuity; identity/style; science/safety; accessibility; legal/platform compliance; audience test at rough/final stage; defect correction; independent verification; final acceptance. | QA Matrix Results, Audience Test Report, Defect/Retake Log, Regression Report, Acceptance Package | Technical PASS is not human signoff. Critical defects block release; lower-risk issues require explicit disposition. |
| P07 — Mastering, delivery, release and lifecycle | Encode platform masters/derivatives; localization/dubbing/subtitles/AD/SDH; delivery QC; metadata; marketing/release package; publication; monitoring; archive; preservation; post-release fixes and learning. | Master/Delivery Packages, Release Manifest, Localization Package, Archive Package, Post-release Issue Log, Retrospective | Release is authorized only for the exact approved master and delivery manifest. Archive is restorable, not merely a folder of files. |
| P08 — Technology-specific branches | 2D, 3D, stop-motion, hybrid, VFX, motion capture, virtual production/real-time, AI-assisted or generative workflows. Select only applicable branches. | Branch-specific assets, capture data, simulations, renders, provenance and validation | A branch has its own inputs, outputs, risks, cost model and checks; it rejoins the shared editorial/evidence path. |
| P09 — Continuous control plane | All 25 source cross-cutting processes run throughout P00–P08, with project-specific owners and metrics. | Live project state, event history, approvals, lineage, budgets, risks, reports and recoverable backups | No process is treated as a one-time late-stage checklist item. |

### 4.1.1 Emergent multi-center production graph

```mermaid
flowchart TB
  INTENT["Intent + desired outcome"] --> SYNTH["Route synthesizer"]
  CONSTRAINTS["Constraints, invariants, risk and resources"] --> SYNTH
  CAP["Capability registry: cycles, agents, tools, people"] --> SYNTH
  SYNTH --> ALT["Candidate routes A / B / C"]
  ALT --> EVAL["Multi-objective evaluation + bounded experiments"]
  EVAL --> GRAPH["Selected temporary capability graph"]
  GRAPH --> ART["Artifact + state fabric"]
  GRAPH --> WORK["Human / automated / hybrid execution"]
  WORK --> ART
  ART --> EVID["Evidence + provenance ledger"]
  EVID --> VERIFY["Verification mesh + risk-triggered decisions"]
  VERIFY --> OUT["Accepted outcome / explicit exception / blocked"]
  OUT --> LEARN["Outcome learning + model/policy versioning"]
  LEARN -. "new evidence; re-plan when useful" .-> SYNTH
  STORY["Story & meaning"] <--> GRAPH
  IDENTITY["Character, style & world identity"] <--> GRAPH
  PERFORMANCE["Action, acting & interaction"] <--> GRAPH
  TIME["Temporal structure, rhythm & editorial"] <--> GRAPH
  SOUND["Voice, music & sound"] <--> GRAPH
  EXPERIENCE["Audience understanding & accessibility"] <--> GRAPH
  TECH["Technology, compute & rendering"] <--> GRAPH
  RIGHTS["Rights, consent & safety"] <--> GRAPH
  RELEASE["Delivery & lifecycle"] <--> GRAPH
```

The graph is not a prescribed route. Its nodes are independent capability centers; the selected graph is temporary and objective-specific. Any center may initiate work, request another center, fork alternatives or trigger replanning. The system must not force every project through every node.

### 4.1 Critical sequence corrections

- **Editorial is a production hub from animatic onward**, not a late stage that starts after all shots are complete. Every publish returns to the current edit for contextual review.
- **Voice has three production windows:** scratch/temp for story and timing; final performance recording before lip-sync in a pre-synced workflow; ADR/loop-group/patching after editorial changes or picture lock. A post-synchronization profile is allowed when explicitly selected; the workflow then uses a scratch reference and must not pretend the order is universal.
- **Music has three windows:** thematic direction in development; temp score/cues in the animatic; final composition, recording, stems and mix in post.
- **Color pipeline is selected and tested early; final grading is after Picture Lock.** This avoids redoing grades against moving edits.
- **Localization is planned early enough to affect script timing, voice strategy, rig/viseme requirements and safe timing margins.** Final localized delivery occurs later.
- **Rights clearance begins before source material is used**, not only at final legal QC. Unclear rights are marked pending/blocked and cannot silently become production inputs.
- **Audience validation occurs before release:** at animatic and rough/final cut, with safe, consent-based and age-appropriate methods. Simulated audience agents can triage hypotheses but do not replace real audience evidence.
- **Technical proof-of-capability happens before scaling:** one representative shot or sequence must exercise the selected production route end-to-end.

## 5. Production profiles and optional branches

The 1,585 source positions are not mandatory for every project. Each position receives a profile applicability label while remaining in the source catalogue.

### 5.1 Complexity profiles

| Profile | Use | Rule |
|---|---|---|
| CORE | Short/simple production, constrained resources, low technical complexity | Mandatory creative, rights, safety, identity, minimum QC, release and archive controls; no optional department overhead |
| STANDARD | Typical short film/episode/regular series | Full shot workflow, dailies, audience tests, cost/schedule, asset and continuity controls, delivery profiles |
| FULL | High-complexity film/series, multi-vendor, heavy VFX/real-time, multi-language or high-risk delivery | Full evidence, specialized departments, technical standards, independent audits, detailed archive and resilience |

### 5.2 Production mode matrix

Each project selects one primary mode and any secondary modes:
- 2D / hand-drawn;
- 3D character animation;
- stop-motion;
- hybrid 2D/3D/live-action;
- VFX-heavy / live-action integration;
- motion capture;
- real-time / virtual production;
- AI-assisted / generative asset or video production;
- episodic/series mode;
- short-form / social derivatives;
- feature/long-form.

A mode activates its own module. Motion capture, virtual production, LED/in-camera VFX and real-time final-pixel workflows are not forced onto projects that do not need them; they are not removed from the catalogue.

### 5.3 Applicability labels

Every source position is mapped to one of:
- `CORE` — always required for the selected project profile;
- `PROFILE_REQUIRED` — required only for a named profile/mode;
- `OPTIONAL` — may be selected with a recorded reason;
- `NOT_APPLICABLE` — explicitly out of scope for this production, with reason;
- `DEFERRED` — retained for a later domain/trigger.

No source item is deleted. Every `NOT_APPLICABLE` or `DEFERRED` label is auditable.

## 6. Canonical production data model

The project is managed through versioned objects, not filenames and chat messages alone.

| Object | Minimum fields |
|---|---|
| Project | project_id, profile, production_modes, audience/platform, delivery profile, owner, policy versions, budget/schedule baseline |
| Series/Season/Episode | stable IDs, show/season bible references, episode scope, canon version, episode dependencies |
| Sequence/Scene/Shot | stable IDs, editorial order, frame/time ranges, script beats, shot brief, priority, complexity, owner, status |
| Asset | asset_id, type, immutable identity/style constraints, version, readiness level, dependencies, rights status, provenance |
| Work Item | work_item_id, responsible role/cycle, objective, required inputs, output contract, dependencies, priority, resource class, budget, retry/timeout/stop policy |
| Artifact | artifact_id, type, immutable content hash, version, schema version, producer, parent inputs, storage URI, validations, approval, lineage |
| Review | review_id, exact artifact/version/hash, reviewer, notes, severity, requested action, decision, timestamp |
| Gate Decision | gate_id, exact input snapshot, criteria results, accountable reviewer, decision, rationale, conditions, expiry |
| Change | change_id, source event, reason, affected objects, dependency closure, regression plan, approvals, supersession links |
| Execution | execution_id, worker/tool/model/backend version, attempts, timestamps, logs, metrics, costs, error/recovery history |
| Release | release_id, exact master hash, deliverable manifest, rights/accessibility/localization checks, platform destination, human authorization |

### 6.1 Stable IDs without destroying the original list

- Keep source ordinal references `SRC-0001 … SRC-1585` as immutable locators to the supplied source.
- Give processes, artifacts, checks and decisions stable semantic IDs in separate namespaces.
- Use hierarchical WBS IDs for human navigation (domain/process/operation), but do not make a change in one section renumber unrelated records.
- Preserve aliases and supersession links. Never rewrite historical source references.

### 6.2 State machine

Work item lifecycle:

`DRAFT → READY → QUEUED → RUNNING → VALIDATING`

Then one of:

- `SUCCEEDED` — technical/contract checks passed; this does not imply creative approval;
- `NEEDS_APPROVAL` — waiting for a named human authority;
- `NEEDS_REVISION` — explicit feedback and return target recorded;
- `BLOCKED` — missing dependency, rights, safety, access or resource;
- `RETRY_WAIT` — retry is permitted by classified error policy;
- `FAILED` — retry exhausted or unrecoverable;
- `CANCELLED` — authorized cancellation;
- `SUPERSEDED` — newer version replaces this one;
- `NEEDS_RECHECK` — upstream change invalidated a previously approved dependency.

Artifact approval is version- and hash-specific. A later edit never inherits approval automatically.

## 7. Multi-center coordination, temporal models and shot subgraphs

### 7.1 No universal production center

AAPS does not designate editorial, assets, story, animation, rendering or any department as the universal production hub. The coordination center is selected per objective and can change as the graph evolves.

For sequence-based screen animation, a temporal/sequence model is often an important capability: it can coordinate sequence IDs, shot IDs, timing, frame ranges, dialogue, sound cues, current shot versions and picture-lock decisions. That does not make editorial the center of every production or the owner of all production state. A standalone character test, interactive experience, procedural world, real-time installation or sound-led work may have a different primary coordination model.

OpenTimelineIO may be evaluated as one interchange adapter for editorial structure. It is not a mandate to replace the selected editor, nor the system's universal source of truth.

### 7.2 Shot lifecycle as a task-specific subgraph

For a conventional character-animation shot, one possible state path is:

`BRIEFED → LAYOUT → BLOCKING → ANIMATION_REVIEW → POLISH → FX/LIGHTING → RENDER → SHOT_QC → CONTEXT_REVIEW → APPROVED_FOR_USE`

This is a candidate subgraph, not a mandatory serial recipe. Layout, rig/asset work, audio preparation, FX tests and other dependencies may be concurrent. A shot may skip inapplicable nodes, add specialized nodes, fork alternatives or return to an earlier node. The exact graph is generated from the shot brief, selected production mode and available capabilities.

A shot brief defines:
- story beat and intended audience effect;
- composition/camera and timing where relevant;
- character/asset identities and style constraints;
- required actions, contacts, reactions and interaction;
- sound/dialogue cues and lip-sync mode;
- expected animation level and allowed holds;
- technical output and delivery format;
- acceptance checks and priority/de-scope alternatives.

**Fully animated shot acceptance:** the output must visibly realize the actions and interactions required by its brief across the shot's frame range. Where the brief calls for acting or interaction, static cards, isolated poses or a slideshow cannot pass as completed animation. Body mechanics, contact, reaction, facial performance, continuity and polish are checked according to the shot's actual demands; there is no universal screen-time percentage that replaces a director-authored brief.

### 7.3 Contextual reviews and turnover events

A review is an event attached to an artifact version and its intended context, not a mandatory department ceremony. A shot review may show the shot alone, in sequence, with sound, with neighboring shots, against the visual bible or in a technical diagnostic view. The reviewer sees the context required for the decision.

A turnover package may include: shot ID, current frame range, audio reference, current brief/animatic version, asset versions, camera/layout, review notes, dependencies and next task. Its exact contents are consumer-driven; do not require irrelevant fields or omit a required dependency.

### 7.4 Parallel readiness and bounded proxies

Assets and shots may proceed with proxies when a downstream task can safely work with them. Use Asset Readiness Levels as a proposed vocabulary:

- ARL-1 — concept/reference only;
- ARL-2 — proxy/blocking-safe;
- ARL-3 — functionally usable for defined tasks;
- ARL-4 — production-ready for approved downstream work;
- ARL-5 — final/published and validated.

These labels and thresholds are calibrated in the pilot. A task declares the minimum readiness it accepts. A proxy cannot silently be promoted to final, and an asset change triggers dependency recheck only for affected consumers unless broader impact is demonstrated.

## 8. Gates, approvals and iteration loops

### 8.1 Retain the source gate identities

G01–G16 remain the source gate IDs and their names are not silently replaced. Each gate is expanded into a machine-readable card with: purpose, entry conditions, exact artifact snapshot, required check IDs, accountable human, consulted roles, budget/schedule/risk view, allowed readiness states, verdict, conditions, evidence and downstream invalidation rules.

| Gate | Decision subject | Accountable authority (target role) |
|---|---|---|
| G01 Project Approval | Project scope, audience, format, resources, brief | Producer / Showrunner |
| G02 Story Approval | Story, dramaturgy, screenplay, facts | Director / Story Lead; science/pedagogy reviewer where applicable |
| G03 Visual Development Approval | Character, environment, style, visual canon | Art Director / Character & Style Owners |
| G04 Composition & Camera Approval | Composition Blueprint and Camera Package | Director / Cinematography Lead |
| G05 Storyboard & Animatic Approval | Temporal, spatial and dramatic model | Director / Editor |
| G06 Asset Readiness | Asset/rig/scene readiness for specific tasks | Asset Supervisor / Rigging Lead |
| G07 Animation Readiness | Shot assembly, briefs, rigs, turnover | Animation Supervisor |
| G08 Animation Approval | Acting, motion, contact, interaction, continuity | Director / Animation Supervisor |
| G09 Effects & Lighting Approval | FX/simulation and lighting intent | VFX/FX and Lighting Supervisors |
| G10 Render Approval | Render completeness, integrity and visual review | Render/Imaging Supervisor plus Director where creative |
| G11 Picture Approval | Editorial cut and picture lock | Director / Editor / Showrunner |
| G12 Sound Approval | Dialogue, music, SFX, mix | Sound Supervisor / Director |
| G13 Final Master Approval | Integrated master | Director / Producer |
| G14 QC Approval | Independent technical, artistic, rights, safety and accessibility QC | QC Lead; domain owners retain their verdicts |
| G15 Delivery Approval | Deliverable set and destination requirements | Producer / Delivery Lead |
| G16 Release Approval | Release of exact approved package | Authorized Producer / Project Owner |

This is a target RACI proposal, not a claim that those role assignments are already implemented. Small teams may combine roles, but the person/agent producing a high-risk deliverable must not be its sole independent approver.

### 8.1.1 Gate contracts — inputs, criteria, outputs and failure action

The machine-readable gate objects contain the complete contract; this compact table exposes the decision surface. The accountable role in §8.1 is the sole A for the proposed RACI. Consulted roles are listed in the JSON record.

| Gate | Class | Required inputs | Core acceptance criteria | Outputs | On failure |
|---|---|---|---|---|---|
| G01 | HARD | Project Brief; Audience & Platform Profile; Production Profile; Initial Budget/Schedule; Risk Register; Rights Intake | Scope, audience, format and intended outcomes are explicit; Delivery destinations and required deliverables are identified; Budget, schedule, capacity and contingency are baselined; Rights, safety, privacy and major risks have owners | Project Charter; Approved Production Baseline | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G02 | HARD | Story Outline; Screenplay; Research Dossier; Source Register; Fact & Pedagogy Record | Causal story structure, character goals and scene functions are clear; Audience and age/format suitability are checked; Factual claims have sources and limits where applicable; Must-not-say and safety constraints are respected | Approved Story/Script Package; Story Continuity Baseline | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G03 | HARD_BEFORE_FINAL_ASSET_BUILD | Character Design Package; Environment/Prop Designs; Style Identity Package; Character Identity Package | Character IDs and immutable features are preserved; Allowed variations and context rules are explicit; Style, palette, silhouette and visual canon are documented; Design is feasible for selected production modes | Approved Visual Development Package; Visual Bible Baseline | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G04 | HARD_BEFORE_STORYBOARD_LOCK | Composition Blueprint; Camera Package; Visual Bible; Shot/Scene Briefs | Composition supports story beat and visual hierarchy; Camera, framing, movement and screen direction are defined; Continuity and readability constraints are checked; Technical parameters match the selected delivery profile | Approved Composition/Camera Packages | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G05 | HARD_BEFORE_SCALE_PRODUCTION | Storyboard Package; Animatic; Editorial Timeline; Shot List; Scratch Dialogue; Temp Sound Map | Complete sequence plays in time and all beats are legible; Pacing, transitions, duration and continuity are reviewed; Audience comprehension test is recorded where required; Retakes and unresolved issues are explicit; no silent edits | Approved Animatic; Shot Turnover Baseline; Editorial Timing Baseline | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G06 | SOFT_PER_ASSET_WITH_HARD_FINAL_USE | Asset Manifest; Design/Identity Constraints; Model/Rig/Environment Packages; Rights Records | Each consuming task declares its minimum ARL; Geometry, rig, materials and dependencies pass task-specific checks; Identity/style constraints and rights status are verified; Proxy use is explicitly bounded; proxy is not mislabeled final | Per-Asset Readiness Record; Approved Asset Publish | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G07 | SOFT_FOR_BLOCKING_HARD_FOR_FINAL_ANIMATION | Shot Turnover Package; Asset Versions/ARL; Rig Test; Audio Reference; Shot Brief; Frame Range | Shot file, camera, timing and dependencies are valid; Required rigs and assets meet the task's minimum ARL; Actions, contacts, acting and sound expectations are specified; Blocking is allowed only within declared prototype conditions | Animation-Ready Shot Package | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G08 | HARD | Blocking/Animation Publish; Acting Reference; Shot Brief; Character/Style Constraints; Audio/Timing | Performance realizes the brief across the shot's frame range; Body mechanics, face, lip sync, contact and reactions meet shot criteria; Character identity and continuity are preserved; Required polish is present; static cards cannot substitute for specified action | Approved Animation Package | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G09 | HARD | Approved Animation; FX/Simulation Package; Lighting Package; Color Pipeline Config | Simulations are stable and repeatable within declared tolerance; Effects and lighting support approved visual intent; No unresolved intersections, flicker or temporal instability; Dependencies and render settings are version-pinned | Approved FX/Lighting Package | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G10 | HARD | Render Job Manifest; Frame Sequence; Render Settings; Checksums; Color Config | Frame range, count, naming and integrity are complete; No missing/duplicate frames or blocking image artifacts; Color transforms and metadata match the project profile; Compute cost, failures and retries are recorded | Approved Render Sequence; Render QC Evidence | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G11 | HARD | Current Editorial Timeline; Approved Shot Publishes; Compositing; Picture Cut | Story, pacing, continuity and shot coverage are approved in context; Picture lock snapshot and exact shot versions are recorded; Open picture retakes are closed or explicitly excepted; Final grade/conform uses this locked picture version | Picture Lock; Locked Editorial Timeline | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G12 | HARD | Final Dialogue/ADR; Music; SFX/Foley; Stems; Mix; Cue Sheet/Rights | Dialogue intelligibility and sync are approved; ADR/patches and language tracks match locked picture; Music/SFX rights and cue sheets are complete; Loudness/channel layout meet the declared delivery profile | Approved Sound Package; Final Mix/Stems | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G13 | HARD | Picture Lock; Final Grade/Conform; Approved Sound; Titles/Captions; Master Candidate | Picture and sound are integrated against exact locked versions; No temp media, missing frames, unresolved sync or title defects; Color and audio match declared technical profile; Master hash and version are fixed for final QC | Approved Final Master Candidate; Master Manifest | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G14 | HARD | Final Master; QA Matrix Results; Regression Report; Science/Safety/Legal/Accessibility Evidence; Audience Test Report | All mandatory checks have evidence and acceptable verdicts; INCONCLUSIVE/UNAVAILABLE/SKIPPED are not treated as PASS; Critical defects are closed; exceptions have authorized dispositions; Independent verifier review is complete | QC Acceptance Package; Defect Disposition Record | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G15 | HARD | Approved Master; Delivery Manifest; Localization/Accessibility Packages; Platform Specs; Checksums | Each destination profile is met; Files, metadata, subtitles, AD/SDH and audio tracks are validated; Checksums, filenames, duration and package structure are correct; Rights and disclosure requirements are satisfied | Approved Delivery Package; Destination-Specific QC Report | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |
| G16 | HARD | Approved Delivery Package; Release Plan; Platform Metadata; Rights/Disclosure Record; Final Signoffs | Release refers to exact approved master and package hashes; No unresolved critical blocker or unapproved exception; Publication destination, timing and owner are explicit; Release record, monitoring and rollback/contact plan are ready | Release Authorization; Release Manifest; Published Release Record | Record NEEDS_REVISION/BLOCKED with evidence, root cause, owner and return target; re-evaluate affected downstream dependencies before resuming. |

### 8.1.2 GENESIS G0–G7 crosswalk (non-equivalent)

GENESIS G0–G7 are project-specific gates and retain their original owner and verdict authority. AAPS G01–G16 are broader production architecture gates. The relationship is many-to-many, not an ID renaming or replacement.

| GENESIS gate | Source meaning | AAPS reference(s) | Boundary |
|---|---|---|---|
| G0 | Научная идея | G02, G14 | Science/fact claims are reviewed during story approval and independently rechecked before final acceptance. |
| G1 | Безопасность | G02, G14, G16 | Safety is considered in story/action design, final QC and release authorization. |
| G2 | Сценарий | G02 | Screenplay approval maps primarily to Story Approval. |
| G3 | Режиссура | G03, G04, G05 | Visual direction, composition/camera and storyboard/animatic are separate AAPS decisions. |
| G4 | Звук | G12 | Final sound approval maps to Sound Approval; scratch/temp sound remains earlier in P02. |
| G5 | Аниматик | G05 | Animatic approval maps to Storyboard & Animatic Approval. |
| G6 | Финальный выпуск | G13, G14, G15 | Final master, independent QC and delivery are separate AAPS decisions. |
| G7 | Релиз | G16 | Release authorization maps to Release Approval. |

**GENESIS rule preserved:** technical `PASS` means the source artifacts and self-checks exist; it does not replace the separately recorded human `signoff`. AAPS consumes the evidence and never writes or overrides GENESIS verdicts.

### 8.1.3 Gate RACI — proposed accountable / responsible / consulted roles

| Gate | A — one accountable decision owner | R — responsible execution | C — consulted specialists |
|---|---|---|---|
| G01 | Producer | Producer | Project Owner, Director, Rights/Legal Lead, Pipeline TD |
| G02 | Director | Director | Showrunner, Story Lead, Science/Pedagogy Reviewer, Producer |
| G03 | Art Director | Art Director | Director, Character Identity Owner, Style Identity Owner, Asset Supervisor |
| G04 | Director | Director | Cinematography Lead, Editor, Art Director |
| G05 | Director | Director | Editor, Story Lead, Sound Supervisor, Audience Research Lead |
| G06 | Asset Supervisor | Asset Supervisor | Rigging Lead, Modeling Lead, Animation Supervisor, Rights/Legal Lead |
| G07 | Animation Supervisor | Animation Supervisor | Layout Lead, Rigging Lead, Editor, Pipeline TD |
| G08 | Director | Director | Animation Supervisor, Character Identity Owner, Editor |
| G09 | VFX/FX Supervisor | VFX/FX Supervisor | Lighting Supervisor, Render Supervisor, Director |
| G10 | Render Supervisor | Render Supervisor | Imaging Supervisor, Pipeline TD, Director |
| G11 | Editor | Editor | Director, Showrunner, Producer, VFX Supervisor |
| G12 | Sound Supervisor | Sound Supervisor | Director, Composer, Dialogue Editor, Rights/Legal Lead |
| G13 | Director | Director | Producer, Editor, Sound Supervisor, Post Supervisor |
| G14 | QC Lead | QC Lead | Independent Verifier, Science/Safety Reviewer, Rights/Legal Lead, Accessibility Lead, Domain Owners |
| G15 | Delivery Lead | Delivery Lead | Producer, Localization Lead, Rights/Legal Lead, Platform Operations |
| G16 | Project Owner | Project Owner | Producer, Release Manager, Rights/Legal Lead, Project Owner |

Combining hats is permitted on small productions; silently having multiple A roles is not. The accountable person is named in each gate record and must have the authority for that decision.

### 8.2 Hard gates and soft gates

- **Hard gates:** rights/consent clearance for use; safety; factual/science correctness where applicable; approved story/canon decisions; final master; release authorization. No bypass through proxy status.
- **Soft gates:** allow `APPROVED_FOR_PROTOTYPING` or `APPROVED_FOR_DEFINED_DOWNSTREAM_TASKS` when a proxy or partial asset is sufficient. Conditions and expiry are explicit.
- **Asset readiness:** per asset and per consuming task, not a global all-or-nothing freeze.
- **Financial greenlight:** after shot breakdown and technical proof, confirm budget, schedule, resource capacity and reserve before scaling. The source suggestion for a new G00 is preserved as a candidate; this blueprint does not silently rename G01–G16 or mint a canonical gate ID.

### 8.3 Verdict vocabulary

`APPROVED`, `APPROVED_FOR_PROTOTYPING`, `APPROVED_WITH_CONDITIONS`, `NEEDS_REVISION`, `BLOCKED`, `REJECTED`, `REVOKED`, `NEEDS_RECHECK`.

Every verdict is tied to exact artifacts, versions, hashes, criteria and a named authority. Automated validators can report `PASS/FAIL/INCONCLUSIVE/UNAVAILABLE/SKIPPED`; they cannot impersonate human approval.

### 8.4 Iteration budgets and stop rules

Every gate, shot and generative task declares:
- expected iteration budget;
- warning threshold and hard escalation threshold;
- retry classes (transient, deterministic input error, quality failure, policy/rights failure);
- cost/time cap;
- owner for escalation;
- stop, simplify, re-scope or cancel options.

No universal numeric retry limit is hard-coded before a pilot measures actual work. The source examples (such as 3 blocking passes or 4 animatic reviews) remain candidate starting points, not industry facts. Repeated failure must trigger a new approach or human decision, never silent infinite regeneration.

### 8.5 Change and regression

A change to story, identity, style, timing, rig, model version, sound, color configuration or delivery profile creates a change event. The dependency graph calculates the affected downstream closure. Previously approved dependent artifacts move to `NEEDS_RECHECK` only where their inputs/criteria were affected. Re-run the relevant QC IDs and regression set; do not rebuild unrelated work.

### 8.6 Failure-mode register and recovery policy

The first ten failure modes are in the machine-readable blueprint. This is a starting register, not a claim that the risk universe is closed.

| ID | Failure mode | Trigger | Required response |
|---|---|---|---|
| FM-01 | Upstream story/animatic change after downstream work | Approved upstream artifact changes | Impact analysis; affected descendants become NEEDS_RECHECK; scoped regression only. |
| FM-02 | Asset or rig below consumer readiness | Consumer task requires higher ARL | Block final work; allow only explicitly approved proxy/prototype tasks. |
| FM-03 | Uncleared reference, music, voice or model | Rights status PENDING/BLOCKED | Prevent publish/use; replace or obtain permission; preserve evidence. |
| FM-04 | Model/tool version drift | Model, endpoint, weights or software version changes | Pin active production version; run benchmark regression before adoption. |
| FM-05 | Repeated generation or retake loop | Iteration/cost/time budget warning or hard limit | Stop automatic retry; classify root cause; escalate or change approach. |
| FM-06 | Render failure or incomplete frames | Missing frames, checksum mismatch or render backend failure | Idempotent retry where safe; quarantine invalid output; preserve job logs. |
| FM-07 | QC false pass or unverified check | Missing evidence, SKIPPED, UNAVAILABLE or INCONCLUSIVE result | Do not count as PASS; require alternate verifier or explicit disposition. |
| FM-08 | Budget/schedule/capacity overrun | Forecast crosses project-approved threshold | Escalate to producer; apply pre-approved de-scope or rebaseline decision. |
| FM-09 | Security/privacy incident | Unauthorized access, leak or consent violation | Stop affected flow, revoke access, preserve audit evidence, follow incident plan. |
| FM-10 | Archive restore failure | Scheduled restore test fails | Block archive-complete status; repair backup chain and repeat restore test. |

### 8.7 Pre-scale financial greenlight (candidate checkpoint)

The source review proposes a financial greenlight after shot breakdown and technical proof. We preserve that proposal as a named checkpoint, without assigning a new canonical gate ID or replacing G01–G16.

Before scaling production, the Producer and Project Owner review:
- bottom-up shot/asset estimates against the approved budget envelope;
- schedule, critical path and team/compute capacity;
- render/API/GPU cost assumptions and contingency;
- MUST_HAVE / SHOULD_HAVE / NICE_TO_HAVE priorities and pre-agreed de-scope paths;
- stop/escalation triggers and remaining high risks.

The checkpoint is a candidate until measured in the vertical-slice pilot and reconciled with the canonical MCR. It must not be used to bypass any existing gate.

## 9. Continuous control plane

The source processes 1561–1585 remain a single shared catalogue. They are operationalized as:

1. Story Continuity Management
2. Character Identity Management (I74 owner)
3. Style Identity Management (I75 owner)
4. Visual Bible Management (C17 owner)
5. Asset Management
6. Version Control
7. Quality Assurance
8. Technical Validation
9. Production Tracking
10. Change Management
11. Risk Management
12. Dependency Management
13. Feedback Management
14. Approval Management
15. Documentation Management
16. Backup Management
17. Performance Monitoring
18. Cost Management
19. Schedule Management
20. Rights Management
21. Data Integrity Management
22. Production Knowledge Management
23. Error Detection and Recovery
24. Automated Regression Testing
25. Production Reporting

Additional captured proposals 1586–1588 (AI provenance/copyright safety, transmedia/community co-creation, workload balancing/anti-crunch) remain explicitly preserved as candidate extensions. Their capabilities are represented in this target control plane where appropriate; their original proposed IDs are not promoted to canonical IDs without registry reconciliation.

### 9.1 Finance, schedule and capacity

- Estimate effort/cost bottom-up from shots, assets, complexity and delivery profiles; reconcile with top-down budget.
- Track planned vs actual cost, schedule, queue time, render/API/GPU usage and cost per shot/finished minute.
- Set contingency based on project risk; do not hard-code a universal percentage.
- Each shot has priority `MUST_HAVE / SHOULD_HAVE / NICE_TO_HAVE` and a pre-approved simplification/de-scope path.
- Forecast critical path and resource bottlenecks; escalate deviations before a gate fails.
- Workload/anti-crunch controls track load, queue pressure, repeated retakes and schedule compression; a near-deadline crisis cannot silently convert into unlimited overtime.

### 9.2 Rights, consent, AI governance and provenance

Rights/clearance starts at research and intake. Every reference, image, model, font, music cue, voice, dataset and external asset carries owner/source, license/permission, permitted uses, territory/term/platform, consent status and restrictions. `PENDING` and `BLOCKED` assets cannot be treated as cleared.

For every AI-assisted/generated artifact, capture where available:
- tool/provider and exact model/version or endpoint;
- prompt/template version and prompt hash (protect confidential prompt contents);
- seed and generation parameters when exposed;
- reference/input artifact IDs and hashes;
- run timestamp, operator/agent and policy version;
- output hash, edit/derivative lineage and human interventions;
- license/terms review, consent and required disclosure state.

Do not promise deterministic regeneration from hosted stochastic systems when seeds/weights are inaccessible. Preserve provenance and comparison tests instead. A model/tool update triggers a regression run on pinned benchmark assets before use in an active production. C2PA Content Credentials may be evaluated for outward-facing provenance; C2PA records verifiable assertions and content history, not whether an assertion is morally or factually true.

### 9.3 Security, backup and data integrity

Use least-privilege access, role separation, secret handling, encrypted transport/storage where appropriate, controlled preview access/watermarks, incident response, immutable audit records and tested restore procedures. The 3-2-1 backup proposal is a baseline candidate; the actual design must include recovery-point/recovery-time targets and periodic restore tests. A backup that has never been restored is not proven.

### 9.4 Audience, accessibility, localization and child-safety

Audience tests are scheduled at animatic and rough/final cut. Use consented, age-appropriate protocols and record questions, observations, limitations and resulting decisions. Automated/simulated panels are hypothesis generators only.

Accessibility is planned from the brief: readable graphics, captions/SDH, audio description where required, contrast and flashing checks, language variants and platform-specific deliverables. For child-directed productions, age appropriateness, privacy, safety, platform designation and local law are reviewed by the responsible human specialist. Legal/platform rules must be rechecked at release time rather than copied as timeless constants.

### 9.5 Episodic / series mode

Series mode adds a series bible, season/episode canon, reusable asset library, shared voice/style/music policies, episode-by-stage matrix, parallel episode scheduling, handoff and season continuity. A change to shared canon or a reusable asset triggers impact analysis across all affected episodes; it does not automatically regenerate every episode.

### 9.6 Marketing and community

Marketing is a lifecycle workstream, not a final-only task: positioning and audience learning begin during development; approved teasers, devlogs, BTS and community feedback can be staged later. No unreleased/private material, child data or uncleared asset is exposed. Community co-creation is opt-in, moderated and rights-cleared.

### 9.7 Quality-system meta-audit

A QC catalogue is not trustworthy merely because it contains many checks. Each check has one stable ID and one versioned definition: domain, owner, method/tool version, expected result or tolerance, severity, applicability (asset/shot/sequence/master), evidence schema and failure action. Stages and gates reference the check ID; they do not restate a competing criterion.

The quality system itself is audited:
- independently recheck a sample of passed outputs;
- track defects that escape to later gates/releases;
- measure false-positive and false-negative behavior where measurable;
- compare reviewer agreement on calibrated samples;
- audit check changes and benchmark drift;
- preserve `PASS`, `FAIL`, `INCONCLUSIVE`, `UNAVAILABLE` and `SKIPPED` as distinct outcomes.

A skipped or unavailable check is a visible coverage gap, not a pass. GENESIS remains owner of its own G0–G7 verdicts; this meta-audit does not replace the GENESIS validator.

## 10. Technical pipeline and interchange policy

- **Editorial interchange:** evaluate OpenTimelineIO for timeline structure and media references; retain editor-native project files as required by the chosen application.
- **Scene/asset interchange:** evaluate OpenUSD for layered, non-destructive scene assembly and cross-tool asset/shot interchange where the chosen toolchain benefits. Do not force USD onto 2D-only or simpler workflows.
- **Color management:** define the color pipeline at project setup; evaluate ACES and OpenColorIO, monitor calibration, transforms and target display profiles. Do not invent one universal color setting.
- **Image sequence/render:** preserve high-quality image-sequence masters and metadata as appropriate; use EXR where the pipeline needs scene-linear/high-dynamic-range interchange. Encoded delivery files are derivatives, not the only preservation master.
- **Render execution:** use a dedicated render manager/backend through an adapter. Blender Studio documents Flamenco; OpenCue is another open render-management candidate. The AAPS orchestration layer must not become a second render farm scheduler.
- **Real-time/offline:** support both offline rendering and real-time final-pixel/virtual production as separate qualified routes. Compare image quality, temporal stability, color, render/capture performance, iteration cost and delivery compatibility before selecting per project.
- **Review:** central, frame-accurate review with versioned comments, shot context and explicit approval records.
- **Conform and delivery:** use explicit interchange/manifests for editorial conform and platform delivery. DCP, IMF, HDR, SDR, web/social derivatives and broadcast packages are profile-dependent.
- **Technical specifications:** frame rate, resolution, color space, loudness, codecs, bit depth, captions and platform constraints are declared in a versioned Delivery Profile. Values are not copied as universal numbers from a critique.

## 11. Roles, decision rights and independent review

Target role catalogue (roles may be combined on small productions, but accountability must remain explicit):

- Project Owner / Executive Producer — scope, strategic priorities, final authorization.
- Producer / Production Manager — budget, schedule, capacity, risk and delivery.
- Showrunner / Series Lead — series canon and episode integration.
- Director — creative intent, story, performance, composition and picture.
- Story/Narrative Lead — screenplay, dramatic structure and continuity.
- Editor — editorial timeline, shot timing, cut and conform.
- Art Director / Visual Development Lead — style, design and visual canon.
- Character/Style Identity Owners — immutable constraints and allowed variations.
- Asset / Rigging Supervisor — asset and rig readiness.
- Layout / Animation Supervisor — shot assembly, acting, animation acceptance.
- VFX/FX / Lighting / Render Supervisors — specialist technical and visual domains.
- Sound Supervisor / Composer — voice, music, effects and mix.
- Science/Pedagogy Reviewer — factual accuracy and age-appropriate explanation where relevant.
- Audience Research / Accessibility Lead — audience protocols and accessibility requirements.
- Rights/Legal/Privacy Lead — permissions, contracts, consent and compliance.
- QC Lead / Independent Verifier — independent evidence review and defect disposition.
- Pipeline/Technical Director — toolchain, interchange, data integrity and execution safety.
- Specialized agents — perform bounded tasks with declared tools, contracts and no self-granted authority.

Each gate has exactly one accountable decision authority. Consulted roles can raise a blocking issue within their domain. High-risk review separates producer and verifier where practical. The production agent cannot approve its own creative canon, rights, safety or release output.

## 12. Reuse boundaries in the existing GENESIS/AAPS ecosystem

This blueprint composes existing owners; it does not create duplicate engines.

| Capability | Existing owner/candidate | Target integration boundary |
|---|---|---|
| Project-specific acceptance and validator | GENESIS G0–G7 and `PRODUCTION_VALIDATOR.py` | GENESIS retains gate verdicts; AAPS consumes evidence read-only |
| Generic dependency/DAG mathematics | COMMONS TaskGraph via existing read-only adapter | Reuse for graph validation/impact math; no execution authority is inferred |
| Evidence integrity / audit patterns | POLYMATH OS proven-audit candidate | Reuse only after API, license and runtime review; preserve SKIPPED/UNAVAILABLE/INCONCLUSIVE |
| Human intent/consent transport | SINGULYAR adapter contract | Reuse only for human communication/consent; not a visual QA engine |
| Editorial / scene interchange | OpenTimelineIO / OpenUSD candidates | Adapter boundary; project editor and asset owners remain explicit |
| Production tracking / publishing | Existing GENESIS tracking; AYON/Kitsu candidates for comparison | Select only after API, licensing, deployment and cost tests |
| Render execution | Blender Flamenco / OpenCue / other qualified backend | Backend adapter; no new generic render scheduler |
| Durable orchestration | PROD-024 research candidates (e.g. Temporal/Argo) | No runtime selected; compare based on durable waits, retries, idempotency, recovery and operations cost |

Important existing evidence gaps remain: the reconstructed MCR is non-canonical; C12/C13/C16/C17/F28 have no direct artifact mapping in the scoped EP001–EP003 coverage map; character-model-sheet status and visual-canon scope conflicts remain unresolved. These are explicit pilot/reconciliation tasks, not permission to invent missing canon.

## 13. Pilot and acceptance plan

The architecture is not considered proven by publication of this document. Validate it through a bounded vertical slice before scaling.

### Pilot slice

Produce one representative fully animated shot or short sequence that exercises:
1. a locked creative brief and shot acceptance criteria;
2. character and style identity constraints;
3. Composition Blueprint and Camera Package;
4. storyboard/animatic timing and editorial handoff;
5. asset/rig readiness and technical proof;
6. visible character acting and interaction where required by the brief;
7. animation blocking → review → polish;
8. sound/dialogue timing;
9. render/compositing/color route;
10. automated technical checks plus independent human review;
11. immutable artifact/version/provenance record;
12. editorial integration and exact approval record.

A static card-only or animatic-only result cannot satisfy the full-animation proof objective.

### Acceptance dimensions

- **Coverage:** every pilot work item maps to a source item, target artifact and owner.
- **Traceability:** every artifact has stable ID, version, hash, producer, input lineage and review history.
- **Editorial integrity:** published shot versions can be inserted into the edit and timing mismatches are detected.
- **Identity/style:** I74/I75 constraints and known unresolved conflicts are not silently overwritten.
- **Animation:** shot brief actions, contacts, reactions and performance are visible and reviewed in motion.
- **Quality:** checks have unique IDs, methods, expected values/tolerances and evidence; skipped/unavailable checks remain visible.
- **Approval:** no automated PASS is misrepresented as human signoff; approval is bound to the exact version/hash.
- **Change safety:** an upstream change triggers scoped impact analysis and only relevant rechecks.
- **Cost/time:** actual effort, render/API cost, queue delay and iteration count are recorded against baseline.
- **Recovery:** failed jobs can be resumed/retried without duplicating irreversible side effects; restore tests succeed.
- **Rights/security:** all inputs are cleared or visibly blocked; access and provenance records are complete.
- **Delivery:** final output matches its Delivery Profile and is independently checked.

Pilot metrics establish real thresholds; this blueprint does not invent universal percentages or iteration limits.

## 14. Build sequence

1. Normalize all 1,585 source positions into stable provenance records without deciding their applicability or implementation.
2. Evaluate every critique, alternative and addition as a distinct candidate; preserve duplicates and conflicting proposals until their relationships are understood.
3. Recover the canonical Master Cycle Registry and original cycle specifications; do not promote reconstructed entries.
4. Map existing capabilities, agents, tools, owners and authority boundaries; identify reuse, adaptation, replacement and genuine gaps.
5. Build the emergent route composer, artifact/state fabric, evidence ledger and verification mesh as separate testable capabilities.
6. Generate alternative production graphs for real objectives; compare routes without assuming a universal central spine.
7. Reconcile source gate G01–G16 with GENESIS G0–G7 without equating their IDs or authorities.
8. Close or explicitly carry forward visual-canon and identity conflicts.
9. Run a real vertical-slice pilot; measure quality, cost, iterations, review latency, failure, autonomy and recovery.
10. Expand only where pilot evidence shows the mechanism generalizes; publish changes through append-only ADR and owner decisions.

## 15. Open evidence and decisions (not silently resolved)

- Canonical Master Cycle Registry and full original cycle specifications.
- Exact C12/C13/C14/C16/C17/I74/I75/F28 artifact contracts and status.
- Mapping of AAPS G01–G16 to project-specific GENESIS G0–G7 without authority confusion.
- Reconciliation of character model-sheet status and line-A/line-B visual canon.
- Exact profile matrix for the intended production formats and platforms.
- Measured ARL thresholds and iteration budgets from the pilot.
- Selection of tracking, durable orchestration, render and scene interchange backends.
- Applicable current legal/platform requirements for child-directed content, synthetic media, privacy, voice consent, rights and accessibility.
- Delivery profile values per destination (resolution, FPS, color, loudness, codec, DCP/IMF/HDR/SDR).
- Verification of source claims and links in Part XI; studio examples are not assumed to be universal internal rules.

## 16. Non-normative external research archive

- [Blender Studio — Design Principles](https://studio.blender.org/tools/overview/design-principles): editorial-centric workflow, centralized review/approval and version control.
- [Blender Studio — Workflow](https://studio.blender.org/tools/pipeline/workflow): edit → shot build → publish → review → update edit → render → approve → deliver loop.
- [Blender Studio — Animation](https://studio.blender.org/tools/pipeline-overview/shot-production/animation): blocking, asset updates, polish, contact/intersection checks and shot handoff.
- [Blender Studio — Editorial](https://studio.blender.org/tools/pipeline-overview/pre-production/editorial): evolving edit with storyboard, previs, playblasts and final renders; shot timing tied to editorial.
- [Netflix Animation — Technology](https://www.prod.netflixanimation.com/technology): end-to-end collaboration, context-rich review, atomic trackable workflows, CI/CD and automation.
- [OpenUSD — Introduction](https://openusd.org/release/intro.html): layered scene description and non-destructive cross-application interchange.
- [OpenTimelineIO — Documentation](https://opentimelineio.readthedocs.io/en/latest/index.html): editorial timeline interchange and external media references.
- [ACES Documentation](https://docs.acescentral.com/): color consistency through production, mastering, presentation and archive.
- [OpenColorIO](https://opencolorio.org/): color management across production applications.
- [C2PA Specifications](https://spec.c2pa.org/): verifiable media provenance assertions and content credentials; not a truth-rating system.
- [The Science Behind Pixar — Story and Art](https://sciencebehindpixar.org/pipeline/story-and-art): story development and storyboard function.
- [The Science Behind Pixar — Rendering](https://sciencebehindpixar.org/pipeline/rendering): rendering as the final image calculation and optimization domain.

These links are retained only as optional research leads and provenance for claims in the source material. They are not our benchmarks, authorities, templates, mandatory dependencies or acceptance criteria. No design decision is accepted because a named studio uses it. Any external claim must be independently verified and any candidate practice must outperform or complement our own measured baseline in a bounded test before it can influence implementation.

---

**Bottom line:** this is a proposed emergent production architecture. It preserves the full source inventory and every review alternative, but does not turn them into a mandatory sequence. It composes production routes from objectives, capabilities, constraints, evidence and observed outcomes. It is not yet a canonical MCR, deployed autonomous runtime or production approval.
