# F30 — Facial Animation Engine v1.0

**Status:** PROPOSED — chat-authored architecture draft; not accepted, not registered in the canonical Master Cycle Registry, and not authorized for production execution.  
**Date:** 2026-12-18  
**Class:** Main Production Cycle · Critical · Autonomous Execution with Human Approval  
**Proposed output:** Approved Facial Animation Package  
**Authority boundary:** This document records the proposed F30 scope from the current design discussion. It does not reconstruct or replace an original F30 specification.

## 1. Purpose

F30 transforms an approved body-animation result into a controlled facial-performance package. It coordinates facial expression, brows, eyes, eyelids, gaze/eye-line, blinks, jaw and base mouth shapes, and micro-expressions while preserving upstream character identity, style, scene layout, camera and body performance.

F30 is not the final lip-sync/dialogue engine. Phoneme-to-viseme timing, dialogue alignment and final speech synchronization belong to the proposed F31 boundary and must not be silently absorbed into F30.

## 2. Scope and non-goals

### In scope
- Facial performance planning and animation.
- Expression selection and temporal shaping.
- Eye direction, eye-line, blink, brow and eyelid animation.
- Jaw motion and non-phonemic/base mouth forms.
- Micro-expression timing where supported by approved direction and performance references.
- Facial-rig and deformation validation.
- Identity, style, continuity and technical validation.
- Reviewable preview, evidence and handoff package.

### Explicitly out of scope
- Creating or changing Character Identity (I74).
- Creating or changing Style Identity (I75).
- Re-authoring body animation (F29), scene layout/blocking (F28), camera (C13) or animatic timing (C14).
- Final phoneme/viseme lip-sync and dialogue synchronization (proposed F31).
- Silent approval, release, or production signoff.

## 3. Inputs

| Input | Proposed role | Evidence/status note |
|---|---|---|
| F29 Body/Character Animation Package | Body motion, timing and performance context | F29 is PROPOSED in the recovered registry snapshot; contract must be recovered/approved |
| F28 Layout & Scene Blocking Package | Scene, character placement and camera context | F28 REGISTERED (reported); original contract remains incomplete |
| C14 Storyboard & Animatic Package | Shot timing, beats and dramatic intent | Recovered scope; original complete contract not yet recovered |
| I74 Character Identity Package | Immutable identity features and allowed variation | Chat-recovered accepted laws; exact schema UNKNOWN |
| I75 Style Identity Package | Style constraints and allowed deviations | Chat-recovered accepted laws; exact thresholds/schema UNKNOWN |
| C17 Visual Bible | Approved visual reference and visual constraints | Recovered acceptance; machine contract not recovered |
| E22–E25 rig/model resources | Facial geometry, rig and deformation resources | IDs/interfaces require registry reconciliation |
| D20 technical standards | Delivery and validation constraints | Exact version/contract must be pinned |
| I59 shot manifest | Shot identity and context | Exact schema/version must be pinned |
| Prop/scene registry | Context for shot continuity | Only where facial performance depends on scene interaction |

Optional evidence may include approved acting references, FACS/action-unit references, motion-capture data, facial capture, phonetic annotations supplied by F31, and human direction notes. Optional inputs never override approved I74/I75 constraints.

## 4. Outputs

F30 proposes to emit a versioned Facial Animation Package containing:

1. package manifest and immutable input references;
2. shot/scene facial-animation data;
3. facial performance plan and expression timeline;
4. brow, eyelid and blink curves;
5. gaze direction and eye-line tracks;
6. jaw and base-mouth animation curves;
7. blendshape/shape-key or equivalent rig-control animation;
8. micro-expression tracks, when justified by the input direction;
9. rig/deformation validation report;
10. identity compliance report;
11. style compliance report;
12. camera/readability and shot-continuity report;
13. technical validation report;
14. preview/render or playblast evidence;
15. editable scene/project file or interoperable animation interchange;
16. human review and approval record.

Exact file formats, mandatory fields and schemas remain TBD pending registry and interface reconciliation.

## 5. Dependencies and handoffs

**Proposed upstream dependencies:** F29, F28, C14, I74, I75, C17, E22–E25, D20 and I59.

**Proposed downstream consumers:** F31 (lip-sync/dialogue), F32, F33, F36–F39 and I67, subject to canonical registry verification.

No dependency edge in this proposal is an executable DAG edge. Required/optional semantics, version constraints, artifact ownership and consumer contracts must be established before integration.

## 6. Core operations

1. Resolve and pin all input artifact versions.
2. Validate shot, character, rig and scene references.
3. Validate facial rig controls, ranges, naming and deformation behavior.
4. Build a facial-performance plan from approved dramatic/acting intent.
5. Map expression intent to supported facial controls or action units.
6. Establish gaze targets and eye-line continuity.
7. Generate brow and eyelid motion.
8. Generate blink events and validate timing/readability.
9. Generate jaw and base-mouth motion without claiming final dialogue lip-sync.
10. Add bounded micro-expression detail only when supported by direction and rig capability.
11. Evaluate deformation, intersections, range limits and rig stability.
12. Check I74 immutable features and context-specific allowed variations.
13. Check I75 style constraints and C17 approved visual references.
14. Check facial readability under the approved camera, framing and shot timing.
15. Compare adjacent shots for expression, gaze and performance continuity.
16. Recalculate affected outputs after upstream changes; record impact and invalidated evidence.
17. Assemble the package, validation evidence and human-review handoff.

## 7. Tooling boundary

Potential implementation tools include Blender, Maya, Unreal Engine, USD/FBX/Alembic interchange, blendshape/shape-key systems, FACS-compatible control maps, facial motion capture and Python-based validators.

These are candidate tools, not selected dependencies. Tool selection requires a capability, licensing, reproducibility, data-lineage and interchange assessment. An AI model may propose or generate controls but cannot approve identity, style or final performance.

## 8. Processing model

The proposed processing sequence is:

`PIN_INPUTS → VALIDATE_RIG → PLAN_PERFORMANCE → BUILD_GAZE_AND_EXPRESSION → ANIMATE_CONTROLS → VALIDATE_MECHANICS → CHECK_IDENTITY_AND_STYLE → CHECK_CONTINUITY → REVIEW → PACKAGE`

A failed critical check blocks approval. Aggregate scores must not conceal a critical I74 identity violation, I75 style violation, invalid rig state, broken shot reference or missing required evidence.

## 9. Validation and acceptance

A package may be marked APPROVED only when all required checks are explicitly PASS and a human approval record exists.

| Dimension | Minimum acceptance condition |
|---|---|
| Input integrity | All required inputs resolve to pinned versions; no silent substitution |
| Rig validity | Required controls exist; values remain within validated ranges |
| Deformation | No unresolved critical deformation, intersection or rig failure |
| Identity | Every critical I74 feature passes; allowed variations are explicitly scoped |
| Style | Every critical I75 constraint passes; no aggregate-score masking |
| Gaze/eye-line | Targets and continuity are valid for the approved shot context |
| Facial readability | Performance remains readable under approved camera/framing/timing |
| Continuity | No unexplained discontinuity across relevant frames/shots |
| Technical delivery | Required files, metadata and interchange checks pass |
| Provenance | Inputs, tool versions, generation/edit history and output hashes are recorded |
| Human review | Named authorized reviewer decision and evidence are present |

Allowed verdicts: PASS, FAIL, UNKNOWN, BLOCKED, NOT_APPLICABLE (only with a recorded rationale). Missing evidence is UNKNOWN or BLOCKED, never PASS. A critical FAIL cannot be averaged away.

## 10. Review and approval

Automated execution may create candidates and validation reports. Human review is required for:
- performance intent and emotional appropriateness;
- identity/style exceptions or proposed canon changes;
- approval of the final Facial Animation Package;
- any override of a failed or blocked check.

An override must record reviewer, scope, rationale, affected checks, expiry/version boundary and follow-up. It cannot rewrite the original failed evidence.

## 11. Change and invalidation rules

Changes to F29 body performance, F28 layout/camera context, C14 timing, I74 identity, I75 style, C17 references, rig/model version or D20 delivery standards trigger an impact assessment.

Only affected artifacts may be recomputed, but every dependent validation must be rerun. Old outputs remain immutable and are marked superseded; no in-place mutation of an approved package.

## 12. Failure, recovery and escalation

- Missing or incompatible upstream artifact → BLOCKED; request the owning cycle to repair it.
- Invalid rig/control mapping → BLOCKED; route to rig/model owner (proposed E22–E25).
- Critical identity mismatch → FAIL; route to I74 owner; do not locally redefine identity.
- Critical style mismatch → FAIL; route to I75/C17 owner as appropriate.
- Camera/readability or timing conflict → return evidence to C13/C14/F28 owner; do not change their artifacts silently.
- Dialogue/phoneme synchronization request → F31 boundary.
- Tool crash or partial output → RECOVERY; discard incomplete candidate state and resume only from verified checkpoints.
- Unresolved cross-cycle ownership or schema conflict → ESCALATED; no guessed interface.

## 13. Proposed lifecycle

`REGISTERED → INPUT_VALIDATION → FACIAL_RIG_VALIDATION → READY → EXPRESSION_PLANNING → FACIAL_MECHANICS → EYE_DIRECTION_SETUP → CONTROL_ANIMATION → VALIDATION → QUALITY_REVIEW → APPROVED → PRODUCTION_HANDOFF`

Exceptional states: `BLOCKED`, `REVISION_REQUIRED`, `RECOVERY`, `ESCALATED`, `REJECTED`.

This lifecycle is a proposal only. It must be reconciled with the canonical AAPS state model before implementation.

## 14. Machine-readable contract sketch

```json
{
  "cycle_id": "F30",
  "name": "Facial Animation Engine",
  "version": "1.0",
  "status": "PROPOSED",
  "authority": "CHAT_AUTHORED_DRAFT",
  "inputs": {
    "F29": "UNVERIFIED_CONTRACT",
    "F28": "RECOVERED_REGISTERED_REPORTED",
    "C14": "RECOVERED_SCOPE",
    "I74": "CHAT_RECOVERED_ACCEPTED_LAWS",
    "I75": "CHAT_RECOVERED_ACCEPTED_LAWS",
    "C17": "RECOVERED_ACCEPTANCE"
  },
  "outputs": ["FacialAnimationPackage", "ValidationEvidence", "HumanApprovalRecord"],
  "validation": "NOT_CHECKED",
  "approval": "PENDING",
  "production_authority": false
}
```

This sketch is descriptive, not a validated JSON Schema or executable cycle contract.

## 15. Architectural invariants

1. F30 does not own or mutate character identity.
2. F30 does not own or mutate style identity.
3. F30 does not rewrite body animation, layout, camera or animatic.
4. F30 does not claim final dialogue lip-sync; that is the F31 boundary.
5. Every input and output is versioned and traceable.
6. No silent fallback, substitution or schema coercion.
7. Critical identity/style failures block approval.
8. Human approval is explicit and attributable.
9. Revisions preserve prior evidence and package history.
10. Partial execution cannot be mistaken for a complete package.
11. A preview is not an approval.
12. A generated score is not proof of acceptance.
13. A dependency proposal is not an executable DAG edge.
14. This proposal does not grant production execution or release authority.

## 16. Open decisions before acceptance

- Confirm F29's canonical name, scope, output schema and approved status.
- Recover the original Master Cycle Registry and verify F30's position/ID.
- Verify E22–E25, D20, I59 and downstream cycle identifiers/contracts.
- Decide canonical rig-control abstraction and interchange format.
- Define measurable deformation, readability and continuity thresholds.
- Define the required review roles and exception policy.
- Validate the boundary and handoff with the existing F31 proposal.
- Convert this draft to the canonical template and record explicit user acceptance.

## 17. Current verdict

**PROPOSED / NOT ACCEPTED / NOT REGISTERED / NOT EXECUTABLE.**

The document captures the proposed F30 design for continued review. It does not establish that F29 is implemented, that F30 tooling exists, that tests pass, or that any production artifact has been generated.
