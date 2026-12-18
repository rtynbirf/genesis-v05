# F36 — Lighting Engine v1.0 (proposal)

**Status:** PROPOSED / SOURCE NOT LOCATED / NOT ACCEPTED  
**Authority:** Working proposal derived from the production-chain discussion and AAPS research dossiers. This file is not an original recovered F36 specification and does not authorize execution.  
**Repository baseline:** `AAPS/registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md` does not register F36 as an accepted cycle. The reported sequence after F33 is therefore retained as a proposal pending original-source reconciliation.

## 1. ID и идентификация

| Field | Value |
|---|---|
| ID | F36 |
| Name | Lighting Engine |
| Category | Main Production — proposed |
| Version | 1.0 proposal |
| Priority | UNKNOWN |
| Execution mode | Plan + automated validation + human approval |
| Primary output | Lighting Package |
| Candidate consumers | F37 Render, F38 Compositing, F39 Final Shot QC, I67 Continuity |
| Status | PROPOSED; no production authority |

## 2. Цель цикла

Преобразовать утверждённые layout, camera, animation, character/world identity и look references в воспроизводимую постановку света для конкретного shot. Сохранить читаемость действия, объём, атмосферу, цветовую непрерывность и соответствие художественному стилю.

F36 отвечает за световую постановку и её машинно-проверяемую фиксацию. Он не меняет композицию, камеру, анимацию, геометрию, идентичность или художественную библию без эскалации владельцу.

## 3. Входные данные

### 3.1 Обязательные (предлагаемый контракт)
- Approved Layout / Scene Blocking Package F28 и точный version/hash.
- Approved Camera Package C13 и Composition Blueprint C12 (read-only constraints).
- Approved Animatic C14: shot timing, action beats, exposure/lighting continuity cues.
- Approved Body Animation F29, Facial Animation F30, Lip Sync F31, Secondary Animation F32, Character FX F33 — только если они существуют и приняты для данного shot; иначе BLOCKED с явным перечнем отсутствующих зависимостей.
- Character Identity I74, Style Identity I75, Visual Bible C17 (read-only).
- World/environment/material/asset manifest и approved look references.
- Color-management config (OCIO/ACES or project-defined equivalent), renderer capability manifest, target display/delivery profile.
- Shot ID, frame range, frame rate, output resolution, versioned project manifest.

### 3.2 Дополнительные
- Reference photography, HDRI, measured light data, location/time/weather references.
- Mood board, exposure targets, lighting diagrams, approved previous shots.
- Render previews and continuity reports from adjacent shots.
- Performance/resource constraints and preview/final quality targets.

Отсутствующая обязательная зависимость не заменяется догадкой. Если в исходной системе другой контракт F36, он имеет приоритет после подтверждения происхождения.

## 4. Выходные артефакты

- Lighting Package (human-readable + machine-readable).
- Light Rig / Lighting Scene data with stable IDs.
- Lighting Setup per shot and per lighting state.
- Light linking, groups, exclusions and contribution manifest.
- Exposure, color temperature, intensity, size, direction, falloff and shadow parameters.
- Environment / HDRI / practical-light references with hashes.
- Color-management and display-transform references.
- Lighting preview/contact sheet and representative frame renders.
- Continuity report across adjacent shots.
- Technical validation report, artistic review record, approval state and provenance manifest.

## 5. Зависимости и границы

| Dependency | Contract | Policy |
|---|---|---|
| F28 Layout | approved scene/blocking | read-only |
| C12/C13 | composition/camera | read-only |
| C14 | timing and shot intent | read-only |
| F29–F33 | motion/face/dialogue/secondary/FX | consume approved versions only |
| I74/I75/C17 | character/style/visual truth | immutable constraints |
| F37 | render | downstream candidate |
| F38 | compositing | downstream candidate |
| F39 | final shot QC | downstream candidate |
| I67 | continuity | bidirectional evidence exchange |

The exact F29–F33 dependency set, required/optional edges and canonical ownership remain UNKNOWN until source reconciliation.

## 6. Основные операции

1. Register shot and resolve dependency closure.
2. Validate source versions, hashes, color configuration and renderer capabilities.
3. Read camera, scene geometry, materials, animation and approved look references.
4. Build lighting intent: key/fill/rim/environment/practicals, motivated sources and lighting states.
5. Assign stable light IDs, groups, links, exclusions and shadow policies.
6. Establish exposure and color pipeline; record units and transforms.
7. Produce low-cost lighting previews and representative diagnostic passes.
8. Check silhouette/readability, facial visibility, material response, shadow continuity and clipping.
9. Compare adjacent shots and validate intentional lighting changes.
10. Submit for artistic approval; freeze approved package and emit provenance.

## 7. Инструменты

- DCC lighting tools (Blender, Maya or project-approved DCC) through versioned adapters.
- OpenColorIO / ACES configuration where adopted by the project.
- HDRI and image-based lighting tools with provenance.
- Renderer-specific light/camera/material capability manifests.
- Image-difference, exposure, histogram, clipping and continuity diagnostics.
- Render manager integration through a declarative job contract; no embedded scheduler ownership in F36.

Tool choice is adapter-level and must not become a hidden architectural dependency.

## 8. Алгоритмы и интеллектуальная логика

- Parse shot intent and approved references into a Lighting Intent Graph.
- Classify sources as key, fill, rim, practical, environment, bounce or effect-motivated.
- Propose a lighting rig constrained by camera, geometry, material and identity data.
- Evaluate screen-space readability and visibility of critical acting beats.
- Compare exposure, color and shadow continuity across shot boundaries.
- Detect clipping, crushed detail, unwanted color casts, flicker risk and light-link leakage.
- Rank proposals by declared quality dimensions; never let a weighted score conceal a critical failure.
- Preserve deterministic seeds and parameter snapshots where the renderer requires them.

AI proposals remain candidates until reviewed; no silent change to approved identity/style/look.

## 9. Промпты

### 9.1 Lighting Plan Prompt
```text
Create a shot-specific lighting plan from the supplied approved scene, camera,
animatic, identity/style constraints and color-management configuration.
Return: motivated light sources, roles, stable IDs, transforms, units,
intensity/exposure, color, size, links, shadow policy, environment contribution,
continuity notes, assumptions and unresolved questions.
Do not alter geometry, camera, composition, animation, character identity or style.
Mark unsupported parameters UNKNOWN. Return a proposed plan, not approval.
```

### 9.2 Lighting Validation Prompt
```text
Validate the lighting package against its exact dependency versions.
Check acting readability, silhouette, facial visibility, exposure/clipping,
material response, color pipeline, shadows, light links, flicker risk,
adjacent-shot continuity, technical reproducibility and provenance.
Return PASS/FAIL/UNKNOWN/BLOCKED per criterion with frame/timecode and evidence.
A critical failure cannot be compensated by an aggregate score.
```

### 9.3 Lighting Recovery Prompt
```text
Classify each defect as local lighting, color-management, renderer capability,
material/asset, camera/composition, animation/continuity, identity/style,
or upstream dependency.
Repair only defects owned by F36. Escalate upstream defects to their owner.
Record before/after parameters, affected frames, hashes and rerun scope.
Never silently mutate locked upstream packages.
```

## 10. Критерии приёмки

| Check | Acceptance |
|---|---|
| Dependency closure and hashes | PASS |
| C12/C13/F28 compliance | PASS |
| C14 timing/acting readability | PASS |
| I74 Character Identity | PASS |
| I75 Style Identity / C17 | PASS |
| Exposure, clipping, color pipeline | PASS |
| Light links, shadows, materials | PASS |
| Adjacent-shot continuity | PASS |
| Renderer reproducibility | PASS |
| Preview and evidence manifest | COMPLETE |
| Human artistic approval | EXPLICIT |
| Critical defects | ZERO |

Until source discovery and formal acceptance, these are proposed gates, not canonical AAPS criteria.

## 11. Условия запуска

**Candidate start:** all mandatory inputs are present, version-pinned and approved; renderer and color configuration are declared; a shot-level lighting intent exists.

**Re-run triggers:** any upstream dependency hash changes; camera or scene changes; animation timing changes; material/asset changes; color config or renderer version changes; lighting parameter changes; continuity defect or QC failure.

No production execution is authorized by this proposal.

## 12. Эскалация

| Defect | Owner |
|---|---|
| Lighting rig / exposure / shadow | F36 |
| Render execution / sampling / render stability | F37 (proposed) |
| Compositing graph / integration | F38 (proposed) |
| Final shot acceptance | F39 (proposed) |
| Character FX | F33 (proposed) |
| Secondary animation | F32 (proposed) |
| Lip sync / dialogue | F31 (proposed) |
| Facial animation | F30 (proposed) |
| Body animation | F29 (proposed) |
| Layout / blocking | F28 (registered-reported in REC-001) |
| Composition | C12 |
| Camera | C13 |
| Character identity | I74 |
| Style identity / visual truth | I75 / C17 |
| Continuity | I67 |
| Technical pipeline | D20 / CAI-08 (if applicable; verify owner) |

## 13. Машина состояний

```text
REGISTERED
  -> INPUT_VALIDATION
  -> DEPENDENCY_CLOSURE
  -> LIGHTING_INTENT
  -> RIG_BUILD
  -> PREVIEW_RENDER
  -> TECHNICAL_VALIDATION
  -> CONTINUITY_REVIEW
  -> ARTISTIC_REVIEW
  -> APPROVED
  -> PRODUCTION_HANDOFF

Side states: BLOCKED, UNKNOWN, REVISION_REQUIRED, RECOVERY,
ESCALATED, REJECTED, SUPERSEDED.
```

Transitions require evidence and actor identity. APPROVED requires explicit human approval and immutable dependency snapshot.

## 14. Intelligence Loop

Capture:
- accepted lighting setups and their shot/context metadata;
- recurring exposure, shadow, flicker and color issues;
- renderer-specific limitations;
- successful continuity solutions;
- render cost and preview-to-final correlation;
- rejected proposals with reason codes.

Reuse is permitted only when scene, camera, materials, renderer, color config and dependency hashes are compatible. Learned patterns may propose changes but may not mutate locked packages or auto-approve a shot.

## 15. Машинный контракт (JSON)

```json
{
  "schema": "aaps.f36.lighting-package",
  "schema_version": "1.0.0-proposal",
  "cycle_id": "F36",
  "status": "PROPOSED",
  "authority": "non_canonical_unaccepted",
  "shot_id": "UNKNOWN",
  "package_version": "0.1.0",
  "inputs": {
    "layout_ref": null,
    "camera_ref": null,
    "composition_ref": null,
    "animatic_ref": null,
    "animation_refs": [],
    "character_identity_ref": null,
    "style_identity_ref": null,
    "visual_bible_ref": null,
    "scene_manifest_ref": null,
    "color_config_ref": null,
    "renderer_capabilities_ref": null
  },
  "lighting": {
    "intent": null,
    "lights": [],
    "environment": null,
    "light_links": [],
    "shadow_policy": null,
    "exposure_policy": null
  },
  "outputs": {
    "lighting_scene_ref": null,
    "preview_manifest_ref": null,
    "diagnostics_ref": null,
    "continuity_report_ref": null,
    "provenance_manifest_ref": null
  },
  "validation": {
    "status": "UNKNOWN",
    "checks": [],
    "critical_defects": [],
    "evidence_refs": []
  },
  "approval": {
    "status": "PENDING",
    "approved_by": null,
    "approved_at": null,
    "evidence_ref": null
  },
  "change_management": {
    "dependency_hashes_required": true,
    "impact_analysis_required": true,
    "full_recheck_after_local_changes": true,
    "upstream_escalation_required": true
  }
}
```

## 16. Архитектурные законы

1. F36 owns lighting decisions only.
2. F36 does not mutate C12 Composition Blueprint or C13 Camera Package.
3. F36 does not mutate F28 Layout/Blocking or approved animation packages.
4. F36 does not mutate I74 Character Identity, I75 Style Identity or C17 Visual Bible.
5. F36 does not replace render execution (candidate F37) or compositing (candidate F38).
6. F36 consumes version-pinned dependencies and records their hashes.
7. Every local change triggers impact analysis and revalidation of affected outputs.
8. A critical failure blocks approval; aggregate scores cannot compensate.
9. Human approval is explicit, attributable and evidence-backed.
10. UNKNOWN is not converted into PASS by inference.
11. No unapproved package is handed downstream as Approved.
12. This proposal does not add F36 to the canonical MCR or authorize production scheduling.

## Контрольная фиксация

F36 v1.0 proposal drafted from available AAPS research and conversation-derived production sequence. Original F36 source specification, exact upstream/downstream contracts and formal acceptance remain **UNKNOWN**. Reconcile against original MCR and F28–F39 specifications before promotion.

**Next in the reported production chain:** F37 — Render Engine. This is a proposed continuation only, not a registry assertion.
