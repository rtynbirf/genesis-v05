# AAPS Visual Contour — Canonical Cycle Specifications v1.0

**Status:** SPECIFIED (canonical for implementation)  
**Date:** 2026-12-18  
**Scope:** C12, C13, C14, C16, C17, I74, I75, F28  
**Principle:** Composition and Identity before Generation. Fail-closed QC. Machine-readable contracts.

This document closes the gap identified in `master_cycle_registry.reconstructed.v0.1.0.json`: the eight cycles were accepted at architectural level but lacked recoverable full specification files in the repository tree.

---

## Shared Architectural Laws (apply to all eight)

1. **Identity before pixels.** I74 (Character) and I75 (Style) are primary sources. C16 must not invent identity.
2. **Composition before generation.** C12 produces Composition Blueprint; C16 consumes it. No “pretty image first”.
3. **Camera is a first-class citizen.** C13 outputs Camera Package; C14 and F28 must honour it.
4. **Two-layer Visual Bible (C17).** Human-readable + Machine-readable. Divergence blocks publication.
5. **No silent mutation of LOCKED packages.** New version + approval required.
6. **Impact-Based Recalculation.** Change in upstream identity/style/composition forces downstream re-validation.
7. **Generation Record is mandatory.** Seed/model/version or explicit `UNAVAILABLE` — never invented values.
8. **Independent PASS/FAIL.** Character Identity and Style Identity scores do not compensate each other.
9. **Human Approval on critical gates.** Automated + Human Approval mode for all Critical cycles.
10. **Handoff is contractual.** Every cycle emits versioned package + quality report + dependency snapshot.

---

## I74 — Character Identity Management

| Field | Value |
|-------|-------|
| ID | I74 |
| English | Character Identity Management |
| Category | Identity / Visual Gatekeeper |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Character Identity Package (versioned) |
| Consumers | C16, C17, F28, F29+ |

**Purpose**  
Own the immutable and versioned identity of every character across the entire production lifetime. Not a single image — a controlled package of features, constraints and allowed variations.

**Core Rules**  
- Character ID is immutable. Design change → new package version, not new ID.  
- Immutable Features have criticality levels (Critical / Important / Soft).  
- Allowed Variations are contextual (costume, age state, emotion range).  
- Identity Score is multi-axis (geometry, silhouette, colour, distinctive marks, costume). Critical defect blocks even if average is high.  
- LOCKED means “do not silently change”; use in generation is allowed.

**Key Outputs**  
- Character Identity Package (JSON + reference boards)  
- Feature criticality matrix  
- Allowed variation catalogue  
- Identity validation report

**Acceptance**  
- All Critical features locked and approved  
- Multi-axis Identity Score thresholds defined  
- Human sign-off recorded

---

## I75 — Style Identity Management

| Field | Value |
|-------|-------|
| ID | I75 |
| English | Style Identity Management |
| Category | Identity / Visual Gatekeeper |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Style Identity Package (versioned) |
| Consumers | C16, C17, F28, F36+ |

**Purpose**  
Own the project’s visual language as a formal, versioned, checkable package (line, form, palette, light, materials, stylisation degree).

**Core Rules**  
- Style ID belongs to the project system, not a single image.  
- Style Reference Board must contain diverse controls (characters, environments, close/wide, lighting conditions).  
- Colour is evaluated under lighting context (local vs final pixel).  
- Style is not a single averaged embedding — separate characteristics + hard prohibitions.  
- New generative model requires recalibration, not automatic Style Package mutation.  
- I74 and I75 PASS/FAIL are independent.

**Key Outputs**  
- Style Identity Package  
- Style Reference Board  
- Palette & material rules  
- Style compliance report

---

## C12 — Composition Design Engine

| Field | Value |
|-------|-------|
| ID | C12 |
| English | Composition Design Engine |
| Category | Visual Development |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Composition Blueprint |
| Consumers | C13, C14, C16, C17, F28 |

**Purpose**  
Convert dramatic and spatial intent of a shot into a formal composition project (placement, depth, hierarchy, readability, emotional force, continuity) **before** any image generation.

**Key Operations**  
1. Ingest scene description + dramatic task  
2. Resolve character/prop/environment presence  
3. Establish visual hierarchy and focal points  
4. Define depth planes and perspective strategy  
5. Encode framing, balance, negative space  
6. Emit Composition Blueprint (machine + human readable)  
7. QC against continuity and readability rules  
8. Human approval gate

**Acceptance**  
- Blueprint contains explicit WHAT / WHERE / WHY / HOW  
- Hard constraints satisfied  
- Minimum quality score + Human Approval

---

## C13 — Camera & Cinematography

| Field | Value |
|-------|-------|
| ID | C13 |
| English | Camera & Cinematography Engine |
| Category | Cinematic Language |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Camera Package |
| Consumers | C14, C16, F28, F36 |

**Purpose**  
Own shot size, angle, lens, position, movement, screen direction, 180° rule, depth of field and continuity of camera language across the sequence.

**Key Domains**  
Shot Size · Camera Angle · Lens & Focal Length · Camera Position · Camera Movement · Screen Direction · 180-degree Rule · Shot Continuity · Depth of Field · Camera-to-Composition Validation (vs C12)

**Acceptance**  
- Camera Package consistent with Composition Blueprint  
- Continuity rules validated  
- Human approval on sequence-critical decisions

---

## C14 — Storyboard & Animatic Production

| Field | Value |
|-------|-------|
| ID | C14 |
| English | Storyboard & Animatic Production |
| Category | Previsualization |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Storyboard Package + Animatic Package |
| Consumers | F28, F29+, G-gates |

**Purpose**  
Build the temporal, spatial and dramatic model of the film — not a sequence of pretty pictures.

**Required Capabilities**  
Storyboard Generation · Shot Sequencing · Timing & Exposure · Character Blocking · Action Continuity · Camera Continuity · Dialogue & Lip-Sync Markers · Sound & Music Cues · Animatic Assembly · Pacing Analysis · Revision Management · Approval & Handoff

**Acceptance**  
- Timing locked to audio where required  
- Continuity (action + camera) validated  
- Handoff package ready for Layout (F28)

---

## C16 — Visual Generation & Reve Production Engine

| Field | Value |
|-------|-------|
| ID | C16 |
| English | Visual Generation & Reve Production Engine |
| Category | Visual Production |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Approved Visual Asset + Generation Record |
| Consumers | C17, F28, F36+ |

**Purpose**  
Generate, edit, compare and publish visual assets under strict control of Composition Blueprint, Camera Package, I74 and I75.

**Hard Rules**  
- Identity Score threshold is project-calibrated (default design target 0.92 — not a guarantee).  
- Generation Record must be reproducible; missing seed/model → record `UNAVAILABLE`.  
- After any local edit, full-frame re-check is mandatory (not only the edited region).  
- Reve capabilities (albums, references, region edit) are integration requirements until verified against real API.

**Acceptance**  
- Separate PASS from I74 and I75  
- Generation Record complete  
- Human approval for release to Visual Bible / Layout

---

## C17 — Visual Bible

| Field | Value |
|-------|-------|
| ID | C17 |
| English | Visual Bible |
| Category | Visual Standard of Truth |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Versioned Visual Bible (Human + Machine layers) |
| Consumers | All downstream production cycles |

**Purpose**  
Single approved visual source of truth. Does **not** invent rules — aggregates, versions and publishes them.

**Structure**  
- **Human-readable:** images, tables, rules, examples for artists/director  
- **Machine-readable:** structured packages, asset IDs, versions, constraints, control rules, source links

**Core Rules**  
1. Every Bible version stores exact dependency versions (I74 packages, I75 package, approved C16 assets).  
2. No silent substitution when I74/I75 update — create update task + compatibility check.  
3. Asset statuses: Reference / Candidate / Approved / Deprecated / Rejected.  
4. Human and Machine layers must be generated from the same source set; divergence blocks publication.  
5. Every rule carries provenance (source, version, decision author, reason).

---

## F28 — Layout & Scene Blocking Engine

| Field | Value |
|-------|-------|
| ID | F28 |
| English | Layout & Scene Blocking Engine |
| Category | Production / Layout |
| Priority | Critical |
| Mode | Automated + Human Approval |
| Primary Output | Layout Scene Package |
| Consumers | F29, F30, F31, F32, F36 |

**Purpose**  
Transform approved Animatic + Composition + Camera + Identity + Style into a production-ready spatial scene (2D / 2.5D / 3D hybrid capable).

**Key Operations**  
1. Animatic Package → Layout Scene  
2. Scene organisation (OpenUSD-friendly)  
3. Character / environment / prop placement  
4. Camera Package transfer + continuity check  
5. Timing, blocking, motion paths  
6. Scale, coordinate systems, depth continuity  
7. Scene Assembly + versioning  
8. Compliance checks vs C12/C13/C14/I74/I75/C17  
9. Handoff to Character Animation (F29)

**Acceptance**  
- Spatial continuity validated  
- Camera continuity vs C13  
- Identity/style constraints respected  
- Human approval for production handoff

---

## Dependency Order (Visual Contour)

```
I74 Character Identity ──┐
I75 Style Identity ──────┼──► C16 Visual Generation ──► C17 Visual Bible
C12 Composition ─────────┤         ▲
C13 Camera ──────────────┘         │
         │                         │
         ▼                         │
      C14 Storyboard / Animatic ───┘
         │
         ▼
      F28 Layout
         │
         ▼
      F29+ Animation
```

---

## Machine Contract Skeleton (common)

```json
{
  "cycle_id": "C12|C13|C14|C16|C17|I74|I75|F28",
  "version": "1.0.0",
  "status": "DRAFT|READY|APPROVED|LOCKED|DEPRECATED",
  "inputs": {},
  "outputs": {},
  "dependencies": [],
  "quality": {
    "minimum_score": 80,
    "hard_constraints_required": true,
    "human_approval_required": true
  },
  "execution": {
    "automatic_start": true,
    "impact_based_recalculation": true,
    "max_revision_attempts": 3
  },
  "approval": {
    "approved_by": null,
    "approved_at": null,
    "approved_version": null
  },
  "provenance": {
    "source_decisions": [],
    "generation_record": null
  }
}
```

---

## Status of this document

- **Architectural status of the eight cycles:** restored and made explicit.  
- **Implementation status:** SPECIFIED — ready for module implementation and contract formalisation.  
- **Next engineering step:** turn each cycle card into executable JSON Schema + validator tests + TaskGraph nodes.

**This closes the “missing original specs” gap for the Visual Contour.**
