# F33 — Character FX Engine v1.0

**Source evidence:** recovered working-pack `77777.txt`, F33 section, lines 2960–3389.  
**Source-declared status:** `REGISTERED`, autonomy `L3`. These are source assertions, not independently verified canonical registry facts.  
**Repository verdict:** RECOVERED SPECIFICATION / CANONICAL REGISTRATION UNKNOWN / NOT EXECUTABLE.  
**Date recorded:** 2026-12-18.

## 1. Identification

| Field | Recovered value |
|---|---|
| Cycle ID | F33 |
| Name | Character FX Engine |
| Category | Main Production |
| Type | Intelligent Production Cycle |
| Priority | Critical |
| Mode | Autonomous Execution + Human Approval |
| Autonomy | L3 (source-declared) |
| Primary output | Approved Character FX Package |
| Downstream consumers | F36, F37, F38, F39, I67 |

## 2. Purpose and responsibility

F33 adds effects attached to or directly associated with a character over already approved animation: particles, glow, sparks, transformation effects, reality↔model transitions, motion trails and energy contours.

F33 also:
- aligns effects with Character Identity and Style Identity;
- maintains continuity and camera readability;
- prepares the effects package for Lighting, Rendering and Compositing.

**Boundary:** F33 adds effects over approved animation. It does not modify F28 layout/blocking, F29 body animation, F30 facial animation, F31 lip sync/dialogue, F32 secondary animation, Character Identity, Style Identity, Camera Package, Composition Blueprint or Animatic. Effects must not replace scientific explanation or damage visual readability.

## 3. Inputs

### Required inputs declared by source

| ID | Input | Owner |
|---|---|---|
| IN-01 | Approved Secondary Animation Package | F32 |
| IN-02 | Approved Lip Sync & Dialogue Package | F31 |
| IN-03 | Approved Facial Animation Package | F30 |
| IN-04 | Approved Body Animation Package | F29 |
| IN-05 | Approved Layout Scene Package | F28 |
| IN-06 | Character Identity Package | I74 |
| IN-07 | Style Identity Package | I75 |
| IN-08 | Character Models / FX Rigging Package | E22–E25 |
| IN-09 | Visual Bible | C17 |
| IN-10 | Technical Production Standards | D20 |
| IN-11 | Shot Manifest | I59 |
| IN-12 | Prop Registry | E |

Optional inputs: previously approved character-FX scenes; particle/VFX presets; render-performance constraints; scientific references (interference, glow, dissolution); continuity notes from I67; 2D/2.5D/3D constraints.

Exact schemas, versions, mandatory semantics and ownership contracts remain to be reconciled.

## 4. Outputs

| ID | Artifact | Purpose |
|---|---|---|
| OUT-01 | Approved Character FX Package | Primary result |
| OUT-02 | Character FX Scene | Scene containing effects |
| OUT-03 | Particle Data | Particle systems |
| OUT-04 | Glow / Emission Data | Glow and emission |
| OUT-05 | Transformation FX Data | Transformation effects |
| OUT-06 | Motion Trail Data | Motion trails |
| OUT-07 | FX Mechanics Validation | Mechanics checks |
| OUT-08 | Continuity Report (FX) | FX continuity |
| OUT-09 | Style Compliance Report | Style compliance |
| OUT-10 | Identity Preservation Report | Identity preservation |
| OUT-11 | Technical Validation Report | Technical checks |
| OUT-12 | Character FX Preview | Review preview |
| OUT-13 | Production Scene File | Editable working scene |
| OUT-14 | Approval Record | Human acceptance evidence |

Serialization formats and artifact schemas are not present in the recovered source.

## 5. Dependencies and consumers

**Required predecessors:** F32, F31, F30, F29, F28, I74, I75, E22–E25, D20. Additional referenced context: C17, I59 and Prop Registry E.

**Consumers:** F36 Lighting, F37 Rendering, F38 Compositing, F39 Final Shot QC, I67 Continuity Control.

These are recovered declarations, not verified executable DAG edges. No handoff may be marked Approved without required evidence and human approval.

## 6. Core operations

1. Input Package Validation.
2. FX Rig Validation — controls, anchors and attachment points.
3. FX Planning — plan effects against Animatic and Visual Bible.
4. Particle Setup.
5. Glow / Emission Setup.
6. Transformation FX Setup — reality↔model transitions.
7. Motion Trail Setup.
8. FX Mechanics Validation.
9. Style & Identity Preservation Check.
10. Camera Visibility Check.
11. Continuity Validation.
12. Impact-Based Recalculation.
13. Production Handoff to F36/F37/F38.

## 7. Tooling

Recovered candidate tools: Blender/Maya; Unreal Engine Niagara/Cascade; Houdini where available; USD/OpenUSD; FBX/Alembic; particle/VFX solvers; procedural FX tools; vision-language models; Python pipeline tools; automated FX validation.

Tool selection is project-specific. This list does not prove that any tool is installed, licensed, integrated or validated.

## 8. Algorithms and intelligent logic

### 8.1 FX Planning Reasoning
Plan effects from the Animatic, Visual Bible and scientific purpose of the scene. Effects should amplify discovery, not replace explanation.

### 8.2 FX Mechanics
Validate source, fade/damping, density, speed, absence of spontaneous appearance and frame-to-frame stability.

### 8.3 Style & Identity Preservation
Effects must not alter character silhouette, palette or recognizability, introduce foreign visual codes, or compete with the characters.

### 8.4 Scientific Honesty
An effect must not present a hypothesis as fact. A magical glow must be identified as metaphor; the scientific mechanism is shown as a separate layer.

### 8.5 Continuity Reasoning
Compare adjacent frames and shots for effect presence, intensity and position.

### 8.6 Impact-Based Recalculation
Changes to F29–F32 trigger recalculation of dependent effects. Changes affecting F28–F32 require expanded checks and escalation. Exact invalidation rules remain to be formalized.

## 9. Operational prompts

### 9.1 Master Character FX Prompt

```text
ROLE:
You are the AAPS Character FX Engine.

INPUT:
- Approved Secondary Animation Package
- Approved Lip Sync & Dialogue Package
- Approved Facial Animation Package
- Approved Body Animation Package
- Approved Layout Scene Package
- Character Identity Package
- Style Identity Package
- FX Rigging Package
- Visual Bible

TASK:
Create production-ready character FX.

REQUIREMENTS:
1. Preserve approved animation.
2. Preserve approved layout and camera.
3. Preserve character identity.
4. Preserve style identity.
5. Maintain FX mechanics (source, damping, density).
6. Maintain continuity.
7. Prepare for Lighting, Rendering and Compositing.

OUTPUT:
- Approved Character FX Package
- Particle Data
- Glow / Emission Data
- Transformation FX Data
- Validation Reports

Never silently modify upstream decisions.
```

### 9.2 FX Validation Prompt

```text
Analyze the character FX.

Check:
- Particle mechanics
- Glow and emission
- Transformation FX
- Motion trails
- Source and damping
- Camera visibility
- Silhouette
- Continuity
- Style compliance
- Character identity preservation
- Scientific honesty

Identify every critical violation.
Return evidence and exact affected objects, curves or frames.
```

### 9.3 FX Recovery Prompt

```text
Identify character FX defects.

Classify each defect:
- Local FX issue
- FX rig issue
- Particle issue
- Glow/emission issue
- Transformation issue
- Trail issue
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
| F32 compliance | PASS |
| F31/F30/F29/F28 compliance | PASS |
| Character Identity | PASS |
| Style Identity | PASS |
| FX Mechanics | PASS |
| Particle / Glow Integrity | PASS |
| Transformation FX | PASS |
| Camera Visibility | PASS |
| Continuity | PASS |
| Scientific Honesty | PASS |
| Technical Integrity | PASS |
| Documentation | Complete |

Critical violations cannot be compensated by an average Quality Score. Missing evidence is UNKNOWN/BLOCKED, never PASS. Human approval is explicit and attributable.

## 11. Launch and rerun conditions

### Launch conditions declared by source
- Approved Secondary Animation Package F32 exists.
- FX rig is validated.
- Effect presets are available.
- Character Identity and Style Identity versions are confirmed.

### Rerun triggers
- Change to F32/F31/F30/F29.
- Change to Layout or Blocking.
- Change to Camera.
- Change to FX rig or model.
- Continuity break detected.
- Change to Style Identity or Character Identity.

## 12. Escalation

| Problem | Owner |
|---|---|
| Secondary Animation | F32 |
| Lip Sync | F31 |
| Facial Animation | F30 |
| Body Animation | F29 |
| Layout / Blocking | F28 |
| Composition | C12 |
| Camera | C13 |
| Character Identity | I74 |
| Style | I75 |
| Model / FX Rig | E22–E25 |
| Lighting | F36 |
| Rendering | F37 |
| Compositing | F38 |
| Technical issues | D20 / CAI-08 |
| Continuity | I67 |
| Critical defect | CAI-10 |

## 13. State machine

Source-declared lifecycle:

`REGISTERED → INPUT_VALIDATION → FX_RIG_VALIDATION → READY → FX_PLANNING → PARTICLE_GLOW_SETUP → TRANSFORMATION_SETUP → TRAIL_SETUP → VALIDATION → QUALITY_REVIEW → APPROVED → PRODUCTION_HANDOFF`

Exceptional states: `BLOCKED`, `REVISION_REQUIRED`, `RECOVERY`, `ESCALATED`, `REJECTED`.

This lifecycle has not been validated against the canonical AAPS state model.

## 14. Intelligence loop

F33 may accumulate successful particle/glow presets, recurring FX-rig errors, transformation defects, motion-trail solutions, FX render-time statistics and conflicts between effects and primary animation.

Learning must not automatically modify approved Identity Packages, Layout, Camera Package or animation.

## 15. Machine-readable contract (recovered source assertion)

```json
{
  "cycle_id": "F33",
  "name": "Character FX Engine",
  "version": "1.0",
  "status": "REGISTERED",
  "autonomy_level": "L3",
  "inputs": {
    "secondary_animation_package_id": null,
    "lip_sync_dialogue_package_id": null,
    "facial_animation_package_id": null,
    "body_animation_package_id": null,
    "layout_scene_package_id": null,
    "character_identity_version": null,
    "style_identity_version": null,
    "fx_rigging_package_id": null,
    "visual_bible_version": null,
    "shot_manifest_id": null,
    "prop_registry_version": null
  },
  "outputs": {
    "character_fx_package": null,
    "character_fx_scene": null,
    "particle_data": null,
    "glow_emission_data": null,
    "transformation_fx_data": null,
    "motion_trail_data": null,
    "fx_mechanics_validation": null,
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
    "fx_mechanics": "NOT_CHECKED",
    "particle_glow_integrity": "NOT_CHECKED",
    "transformation_fx": "NOT_CHECKED",
    "camera_visibility": "NOT_CHECKED",
    "continuity": "NOT_CHECKED",
    "scientific_honesty": "NOT_CHECKED",
    "technical_integrity": "NOT_CHECKED"
  },
  "approval": {"status": "PENDING", "approved_by": null, "evidence_id": null},
  "dependencies": ["F32", "F31", "F30", "F29", "F28", "I74", "I75", "E22-E25", "D20"],
  "change_management": {
    "impact_analysis_required": true,
    "full_recheck_after_local_changes": true,
    "upstream_escalation_required": true
  }
}
```

The JSON is reproduced as a recovered contract sketch, not a validated schema. Null identifiers and `NOT_CHECKED` values are not proof of readiness or approval.

## 16. Architectural laws

1. F33 does not modify Secondary Animation F32.
2. F33 does not modify Lip Sync F31, Facial Animation F30 or Body Animation F29.
3. F33 does not modify Layout F28 or approved Blocking.
4. F33 does not modify Camera Package or Composition Blueprint.
5. F33 does not modify Character Identity or Style Identity.
6. F33 does not rewrite the Animatic.
7. F33 owns character effects layered over approved animation.
8. Effects do not replace scientific truth.
9. All inputs, outputs, presets and changes must be versioned and traceable.
10. Critical identity/style/scientific-honesty failures block approval.
11. A preview is not an approval.
12. Unapproved output is not handed downstream as Approved.

## 17. Reconciliation register

Before canonical acceptance:
- independently verify the source claim `REGISTERED` against the canonical MCR;
- pin schemas and versions for every input and output;
- reconcile F32/F31/F30/F29/F28 package contracts;
- verify E22–E25, D20, I59, Prop Registry E, CAI-08 and CAI-10 identifiers;
- define measurable particle, emission, transformation, trail, camera and continuity thresholds;
- define reproducibility/cache provenance and tool-version capture;
- verify F36/F37/F38/F39/I67 consumer contracts;
- validate state transitions and human approval roles.

**Current verdict: RECOVERED SPECIFICATION / SOURCE-CLAIMED REGISTERED / CANONICAL STATUS UNKNOWN / NOT EXECUTABLE.**
