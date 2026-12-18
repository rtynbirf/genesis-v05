# F32 — Secondary Animation Engine v1.0

**Evidence status:** WORKING-PACK RECOVERED SPECIFICATION; source text claims `REGISTERED`, but canonical MCR registration has not been independently verified.  
**Repository status:** RECOVERED / PROPOSED FOR RECONCILIATION — not promoted to canonical status and not authorized for production execution.  
**Source:** Library working-pack `77777.txt`, version 1; F32 specification section recovered from the source text.  
**Date recorded:** 2026-12-18  
**Category in source:** Main Production · Intelligent Production Cycle · Critical · Autonomous Execution + Human Approval (L3)  
**Primary output:** Approved Secondary Animation Package

> Provenance rule: the source's machine contract says `status: REGISTERED`. This is preserved as a source assertion, not accepted as proof of canonical AAPS registration. The canonical Master Cycle Registry remains unrecovered.

## 1. ID and identification

| Field | Source value |
|---|---|
| Cycle ID | F32 |
| Name | Secondary Animation Engine |
| Category | Main Production |
| Type | Intelligent Production Cycle |
| Priority | Critical |
| Mode | Autonomous Execution + Human Approval |
| Autonomy level | L3 (source-declared; not independently validated) |
| Primary result | Approved Secondary Animation Package |
| Downstream consumers | F33, F36, F37, F38, F39, I67 |

## 2. Purpose and responsibility

F32 converts approved primary character performance into secondary dynamics: hair, cloth, accessories, animal tails/ears, attached props and limited environment reactions where explicitly required by the scene.

F32 is responsible for:
- hair and cloth dynamics;
- inertia of accessories (e.g. headbands, scarves, belts, bags);
- tails and ears of animal characters;
- reactions of props attached to a character;
- light environment reactions (foliage, curtains, dust) only when specified by the scene;
- preservation of Character Identity and Style Identity;
- preparation of the approved result for F33 Character FX.

**Boundary:** F32 adds secondary dynamics over approved primary animation. It does not modify F31 Lip Sync, F30 Facial Animation, F29 Body Animation, F28 Layout/Blocking, Camera Package, Composition Blueprint, Character Identity, Style Identity or Animatic.

## 3. Inputs

### 3.1 Required inputs declared by the source

| ID | Input | Owner |
|---|---|---|
| IN-01 | Approved Lip Sync & Dialogue Package | F31 |
| IN-02 | Approved Facial Animation Package | F30 |
| IN-03 | Approved Body Animation Package | F29 |
| IN-04 | Approved Layout Scene Package | F28 |
| IN-05 | Character Identity Package | I74 |
| IN-06 | Style Identity Package | I75 |
| IN-07 | Character Models / Rigging Package, including secondary rig | E22–E25 |
| IN-08 | Visual Bible | C17 |
| IN-09 | Technical Production Standards | D20 |
| IN-10 | Shot Manifest | I59 |
| IN-11 | Prop Registry | E |

### 3.2 Optional inputs declared by the source

- Previously approved secondary-animation scenes.
- Cloth/hair simulation presets.
- Simulation performance constraints.
- Scene wind and atmospheric notes.
- Continuity notes from I67.
- 2D / 2.5D / 3D constraints.

The exact schemas, version pins, required/optional semantics and ownership contracts remain to be reconciled.

## 4. Outputs

The source machine contract declares:

1. Approved Secondary Animation Package;
2. Secondary Animation Scene;
3. Hair & Cloth Motion Data;
4. Accessory Inertia Data;
5. Tail & Ear Motion Data;
6. Prop Reaction Data;
7. Secondary Mechanics Validation;
8. Continuity Report;
9. Style Compliance Report;
10. Identity Preservation Report;
11. Technical Validation Report;
12. Approval Record.

No artifact schema or serialization format is established by this recovered text.

## 5. Dependencies and handoffs

**Declared upstream dependencies:** F31, F30, F29, F28, I74, I75, E22–E25 and D20.

**Declared downstream consumers:** F33 Character FX, F36 Lighting, F37 Rendering, F38 Compositing, F39 Final Shot QC and I67 Continuity Control.

These are recovered dependency declarations, not yet verified executable DAG edges. F32's output must not be handed to F33 as Approved until required checks and human approval are evidenced.

## 6. Core operations

1. Input Package Validation — verify required inputs and pinned versions.
2. Secondary Rig Validation — validate hair, cloth, accessory, tail/ear controls.
3. Motion Source Analysis — analyze F29–F31 primary motion as the source of inertia.
4. Hair Dynamics Setup.
5. Cloth Dynamics Setup.
6. Accessory Inertia Setup.
7. Animal Secondary Setup — tails and ears.
8. Prop Reaction Setup — attached props.
9. Environment Reaction Setup — limited reaction only where specified.
10. Secondary Mechanics Validation.
11. Style & Identity Preservation Check.
12. Camera Visibility Check.
13. Continuity Validation.
14. Impact-Based Recalculation.
15. Production Handoff to F33 and downstream consumers.

## 7. Tooling

The source identifies the following candidate tooling:
- Blender / Maya;
- Unreal Engine;
- USD / OpenUSD;
- FBX / Alembic;
- cloth and hair simulation solvers;
- spring / inertia rigs;
- procedural secondary-animation tools;
- vision-language models;
- Python pipeline tools;
- automated secondary-animation validation.

Tool choice is project-configuration dependent; this list does not mandate a specific engine or prove integration readiness.

## 8. Algorithms and intelligent logic

### 8.1 Motion Source Reasoning

Primary motion from F29–F31 is the source of inertia. Secondary dynamics must not contradict or visually overpower the approved primary performance.

### 8.2 Secondary Mechanics

Validate damping, lag, weight, absence of rubber-like behavior, absence of spontaneous motion without a source, and temporal stability.

### 8.3 Cloth & Hair Consistency

Hair and cloth must preserve the shape and character defined by I74/I75. They must not alter the character silhouette outside approved variation; identity or style conflicts are escalated.

### 8.4 Animal Secondary

Tails and ears of animal characters respond to movement and emotion while preserving recognition and avoiding unsafe or physically incoherent behavior.

### 8.5 Continuity Reasoning

Compare adjacent frames and shots for hair, cloth, accessories, tail/ear positions and attached-prop state.

### 8.6 Impact-Based Recalculation

When primary animation changes, recalculate only dependent secondary elements. Changes affecting F28–F31 require expanded validation and escalation where upstream artifacts are implicated.

## 9. Operational prompts

### 9.1 Master Secondary Animation Prompt

```text
ROLE:
You are the AAPS Secondary Animation Engine.

INPUT:
- Approved Lip Sync & Dialogue Package
- Approved Facial Animation Package
- Approved Body Animation Package
- Approved Layout Scene Package
- Character Identity Package
- Style Identity Package
- Character Rigging Package (secondary rig)
- Visual Bible

TASK:
Create production-ready secondary animation.

REQUIREMENTS:
1. Preserve approved primary animation.
2. Preserve approved layout and camera.
3. Preserve character identity.
4. Preserve style identity.
5. Maintain secondary mechanics (inertia, damping, weight).
6. Maintain continuity.
7. Prepare for Character FX.

OUTPUT:
- Approved Secondary Animation Package
- Hair & Cloth Motion Data
- Accessory Inertia Data
- Validation Reports

Never silently modify upstream decisions.
```

### 9.2 Secondary Validation Prompt

```text
Analyze the secondary animation.

Check:
- Hair and cloth mechanics
- Accessory inertia
- Tail and ear motion
- Prop reaction
- Environment reaction
- Damping and weight
- Camera visibility
- Silhouette
- Continuity
- Style compliance
- Character identity preservation

Identify every critical violation.
Return evidence and exact affected objects, curves or frames.
```

### 9.3 Secondary Recovery Prompt

```text
Identify secondary animation defects.

Classify each defect:
- Local secondary issue
- Secondary rig issue
- Damping/weight issue
- Cloth/hair conflict
- Accessory conflict
- Animal secondary conflict
- Style conflict
- Identity conflict
- Primary animation conflict
- Upstream dependency issue

Repair only locally authorized defects.
Escalate upstream conflicts.
Revalidate all affected dependencies.
```

## 10. Acceptance criteria

| Check | Required verdict |
|---|---|
| F31 compliance | PASS |
| F30 / F29 / F28 compliance | PASS |
| Character Identity | PASS |
| Style Identity | PASS |
| Secondary Mechanics | PASS |
| Cloth & Hair Integrity | PASS |
| Accessory Inertia | PASS |
| Animal Secondary | PASS |
| Camera Visibility | PASS |
| Continuity | PASS |
| Technical Integrity | PASS |
| Documentation | Complete |

Critical violations cannot be compensated by an average Quality Score. Missing evidence is UNKNOWN/BLOCKED, not PASS. Human approval must be explicit and attributable.

## 11. Launch and rerun conditions

### Launch conditions declared by the source
- Approved Lip Sync & Dialogue Package F31 is available.
- Secondary rig is validated.
- Models and simulation presets are available.
- Character Identity and Style Identity versions are confirmed.

### Rerun triggers
- Change to F31 / F30 / F29.
- Change to Layout or Blocking.
- Change to camera.
- Change to secondary rig or model.
- Continuity break detected.
- Change to Style Identity or Character Identity.

## 12. Escalation

| Problem | Owner / destination |
|---|---|
| Lip Sync | F31 |
| Facial Animation | F30 |
| Body Animation | F29 |
| Layout / Blocking | F28 |
| Composition | C12 |
| Camera | C13 |
| Character Identity | I74 |
| Style | I75 |
| Model / secondary rig | E22–E25 |
| Character FX handoff | F33 |
| Technical issues | D20 / CAI-08 |
| Continuity | I67 |
| Critical defect | CAI-10 |

## 13. State machine

Source-declared lifecycle:

`REGISTERED → INPUT_VALIDATION → SECONDARY_RIG_VALIDATION → READY → MOTION_SOURCE_ANALYSIS → HAIR_CLOTH_SETUP → ACCESSORY_ANIMAL_SETUP → PROP_ENV_SETUP → VALIDATION → QUALITY_REVIEW → APPROVED → PRODUCTION_HANDOFF`

Exceptional states: `BLOCKED`, `REVISION_REQUIRED`, `RECOVERY`, `ESCALATED`, `REJECTED`.

The source lifecycle is preserved as recovered text. It is not yet validated against the canonical AAPS state model.

## 14. Intelligence loop

The source proposes accumulating:
- successful hair and cloth presets;
- recurring secondary-rig errors;
- common accessory-inertia problems;
- successful tail/ear solutions;
- simulation-time statistics;
- cases of conflict between primary and secondary animation.

Learning must not automatically modify approved Identity Packages, Layout, Camera Package or primary animation.

## 15. Machine-readable contract (recovered source assertion)

```json
{
  "cycle_id": "F32",
  "name": "Secondary Animation Engine",
  "version": "1.0",
  "status": "REGISTERED",
  "autonomy_level": "L3",
  "inputs": {
    "lip_sync_dialogue_package_id": null,
    "facial_animation_package_id": null,
    "body_animation_package_id": null,
    "layout_scene_package_id": null,
    "character_identity_version": null,
    "style_identity_version": null,
    "secondary_rigging_package_id": null,
    "visual_bible_version": null,
    "shot_manifest_id": null,
    "prop_registry_version": null
  },
  "outputs": {
    "secondary_animation_package": null,
    "secondary_animation_scene": null,
    "hair_cloth_motion_data": null,
    "accessory_inertia_data": null,
    "tail_ear_motion_data": null,
    "prop_reaction_data": null,
    "secondary_mechanics_validation": null,
    "continuity_report": null,
    "style_compliance_report": null,
    "identity_preservation_report": null,
    "technical_validation_report": null,
    "approval_record": null
  },
  "validation": {
    "primary_animation_compliance": "NOT_CHECKED",
    "layout_compliance": "NOT_CHECKED",
    "character_identity": "NOT_CHECKED",
    "style_identity": "NOT_CHECKED",
    "secondary_mechanics": "NOT_CHECKED",
    "cloth_hair_integrity": "NOT_CHECKED",
    "accessory_inertia": "NOT_CHECKED",
    "animal_secondary": "NOT_CHECKED",
    "camera_visibility": "NOT_CHECKED",
    "continuity": "NOT_CHECKED",
    "technical_integrity": "NOT_CHECKED"
  },
  "approval": {
    "status": "PENDING",
    "approved_by": null,
    "evidence_id": null
  },
  "dependencies": [
    "F31",
    "F30",
    "F29",
    "F28",
    "I74",
    "I75",
    "E22-E25",
    "D20"
  ],
  "change_management": {
    "impact_analysis_required": true,
    "full_recheck_after_local_changes": true,
    "upstream_escalation_required": true
  }
}
```

The JSON is reproduced as a recovered contract sketch. It has not been validated against a canonical schema; null IDs and NOT_CHECKED fields are not evidence of runtime readiness or approval.

## 16. Architectural laws

1. F32 does not modify Lip Sync F31.
2. F32 does not modify Facial Animation F30.
3. F32 does not modify Body Animation F29.
4. F32 does not modify Layout F28 or approved Blocking.
5. F32 does not modify Camera Package or Composition Blueprint.
6. F32 does not modify Character Identity or Style Identity.
7. F32 does not rewrite the Animatic.
8. F32 owns secondary dynamics layered over primary animation.
9. All changes are versioned.
10. All dependencies are recorded.
11. Any local edit requires a full re-check of the affected package.
12. Unapproved results are never handed to F33 as Approved.

## 17. Reconciliation gaps and current verdict

Before canonical acceptance:
- verify F32's registry entry and the source claim `REGISTERED`;
- reconcile F31's canonical status and exact interface;
- verify F29/F30/F28 input package names and schemas;
- verify E22–E25, D20, I59, Prop Registry E and CAI-08/CAI-10 identifiers;
- define simulation determinism, cache provenance, reproducibility and performance thresholds;
- define exact output formats, approval roles and state transitions;
- validate the downstream handoff to F33.

**Current repository verdict: RECOVERED WORKING-PACK SPECIFICATION / CANONICAL STATUS UNKNOWN / NOT EXECUTABLE.**

No production run, approval, release or executable DAG edge is created by recording this document.
