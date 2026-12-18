# AAPS-MCR-REC-001 — Master Cycle Registry Reconstruction Snapshot

**Snapshot date:** 2026-12-17  
**Status:** PARTIAL RECONSTRUCTION FROM ACCEPTED CHAT DECISIONS  
**Authority:** User-approved decisions and cycle specifications recorded in prior AAPS work; repository reconciliation pending.  
**Important:** This is not a claim that the complete original Master Cycle Registry has been recovered. It is a provenance-labelled reconstruction of entries for which prior decisions are available. Missing fields remain UNKNOWN rather than inferred.

## 1. Why this file exists

The current AAPS repository contains research dossiers but the canonical Master Cycle Registry and full specifications for several already accepted cycles were not found in the inspected repository tree. Prior AAPS work, however, contains explicit user approvals and detailed cycle decisions.

This snapshot restores those decisions to the repository so that they are not confined to chat. It must be reconciled against the original full specifications if/when they are located.

## 2. Status semantics

- **ACCEPTED / LOCKED (decision):** user accepted the cycle architecture/specification or its architectural laws in prior work. This does not imply that every implementation or machine-readable contract is complete.
- **REGISTERED (reported):** a prior registry update explicitly reported this status. Verify against the canonical registry when available.
- **SPECIFIED / PENDING:** specification exists, but acceptance was not established.
- **PROPOSED:** concept or next-cycle suggestion only.
- **UNKNOWN:** not enough evidence to assign a value.

## 3. Reconstructed registry

| ID | Name | Version | Reconstructed status | Priority / mode | Primary responsibility | Evidence confidence |
|---|---|---:|---|---|---|---|
| C11 | Upstream story / narrative input cycle (exact canonical name UNKNOWN) | UNKNOWN | UNKNOWN | UNKNOWN | Supplies story/scene intent to composition and camera design | Mentioned as predecessor in accepted pipeline |
| C12 | Composition Design Engine | 1.0 | ACCEPTED / LOCKED | UNKNOWN | Formalizes composition task as Composition Blueprint before visual embodiment | User-approved; detailed prior specification reported |
| C13 | Camera & Cinematography Engine (exact canonical title to reconcile) | 1.0 | ACCEPTED / LOCKED | UNKNOWN | Formalizes camera and cinematographic decisions before storyboard/animatic | User-approved; detailed prior specification reported |
| C14 | Storyboard & Animatic Production | 1.0 | ACCEPTED | UNKNOWN | Builds temporal, spatial and dramatic previsualization; animatic and production handoff | User explicitly accepted |
| C16 | Visual Generation & Reve Production Engine | 1.0 | ACCEPTED / LOCKED | Critical; Automated + Human Approval | Generates visual assets against composition, camera, identity and style constraints; emits Approved Visual Asset and Generation Record | User-approved; detailed prior specification reported |
| C17 | Visual Bible | 1.0 | ACCEPTED | Critical; Automated assembly + Human Approval | Single source of visual truth with human-readable and machine-readable layers | User-approved; machine contract separately reported DRAFT |
| I74 | Character Identity Management | 1.0 | ACCEPTED / LOCKED | Critical; Automated + Human Approval | Owns immutable Character ID, immutable features, criticality and context-specific allowed variations | User-approved architectural laws |
| I75 | Style Identity Management | 1.0 | ACCEPTED / LOCKED | Critical; Automated + Human Approval | Owns versioned Style Identity Package and visual-language/style compliance constraints | User-approved; six architectural rules accepted |
| F28 | Layout & Scene Blocking Engine | 1.0 | REGISTERED (reported) | L3; execution with human approval | Layout, environment/character/prop/camera placement, blocking and continuity validation | Prior registry update reported REGISTERED; verify canonical record |
| F29 | Character Animation Engine | 1.0 | PROPOSED NEXT | UNKNOWN | Character animation following approved layout/blocking | Named as next cycle after F28; no acceptance evidence |
| F30 | Facial Animation Engine | 1.0 | PROPOSED (chat-authored draft) | Critical; autonomous execution + human approval (proposed) | Facial expression, gaze, brows, eyelids, blinks, jaw and base-mouth animation; excludes final dialogue lip-sync | Draft recorded in AAPS/cycles; not accepted, canonical or executable |
| F32 | Secondary Animation Engine | 1.0 | SOURCE-CLAIMED REGISTERED; CANONICAL STATUS UNKNOWN | Critical; autonomous execution + human approval (L3 source-declared) | Secondary dynamics: hair, cloth, accessories, animal tails/ears, attached props and limited scene reactions | Recovered from working-pack; exact canonical registration, schemas and executable dependencies unverified |
| F33 | Character FX Engine | 1.0 | SOURCE-CLAIMED REGISTERED; CANONICAL STATUS UNKNOWN | Critical; autonomous execution + human approval (L3 source-declared) | Character-attached particles, glow/emission, transformation effects, motion trails and energy contours | Recovered from working-pack; exact canonical registration, schemas and executable dependencies unverified |

## 4. Accepted architecture and dependency contour

The following sequence is supported by prior accepted decisions:

`C11 → (C12 Composition + C13 Camera) → C14 Storyboard & Animatic → F28 Layout & Scene Blocking`

Visual identity / style and visual production constraints:

`I74 Character Identity + I75 Style Identity → C16 Visual Generation → C17 Visual Bible`

Important nuance: C17 aggregates and versions approved visual truth; it does not silently rewrite or override I74/I75 identity and style rules. C16 performs separate character-identity and style-compliance checks. C12 formalizes composition before visual embodiment in C16.

The exact edge direction, required/optional status and version constraints between every pair must be reconciled against the original machine-readable cycle contracts. The diagram above records the accepted high-level contour, not a complete executable DAG.

## 5. Confirmed architectural laws

### I74 — Character Identity

- Character ID is immutable.
- Immutable Features are explicitly enumerated and carry criticality levels.
- Allowed Variations are context-specific, not globally permissive.
- Identity acceptance is multi-component; one average score cannot conceal a critical-feature failure.
- LOCKED means the approved identity package is immutable for downstream use; changes require a new version/review path rather than silent mutation.

### I75 — Style Identity

- Style identity is managed independently from character identity.
- Style compliance is a separate acceptance dimension from I74 character identity.
- Critical style-axis failures block acceptance even if an aggregate score is high.
- Style packages are versioned and have explicit allowed/forbidden deviations and compliance thresholds.
- Recalibration must be explicit and versioned; it must not silently mutate locked downstream assets.
- Six rules were accepted as architectural laws in prior work; the complete verbatim six-rule list must be restored from the original specification before claiming this section is exhaustive.

### C12 / C16 / C17

- C12 produces the formal Composition Blueprint before C16 visual embodiment.
- C16 records a Generation Record and applies identity/style checks.
- Any local edit to a generated asset triggers a mandatory full re-check.
- C17 is the single source of visual truth, assembled in human-readable and machine-readable layers.
- C17 preserves exact source versions and provenance; it does not silently update upstream identity/style rules.
- C17 asset statuses include Reference, Candidate, Approved, Deprecated and Rejected (reconcile exact enum spelling/casing against the original schema).

### C14 — Storyboard & Animatic

C14 is not merely a collection of storyboard images. Its accepted scope includes:
- temporal, spatial and dramatic model;
- Composition Blueprint and Camera Package linkage;
- action continuity and camera continuity checks;
- timing and exposure;
- dialogue markers and sound cues;
- pacing analysis;
- Animatic Package and production handoff;
- revision management with impact analysis.

The prior specification was reported as having 16 sections, 12 main operations and 13 output artifacts. Restore the complete artifact list and operation definitions from the original specification before using those counts as machine validation rules.

## 6. F28 handoff details recovered from prior work

F28 Layout & Scene Blocking Engine v1.0 was reported as REGISTERED, priority L3.

Inputs: C12, C13, C14, I74, I75 and C17.

Outputs: Layout Scene Package; environment, character, prop and camera layout; blocking; continuity and validation reports.

F28 preserves upstream composition, camera, animatic, Character Identity and Style Identity. Escalation routes to C12/C13/C14/I74/I75 when an upstream constraint is violated.

This entry is marked **REGISTERED (reported)**, not independently verified against the missing canonical registry. Exact input optionality, output schema, operations and acceptance criteria remain to be reconciled.

F29 Character Animation Engine v1.0 was named as the next cycle after F28. It remains PROPOSED until its specification and acceptance are recovered.

## 7. Registry fields still missing

The following cannot safely be fabricated from the recovered context:

- complete registry ID inventory and canonical ordering;
- exact canonical titles for C11/C13 and any additional cycles;
- full category/type/priority/mode fields for every cycle;
- exact required/optional input declarations;
- complete output artifact IDs and schemas;
- full producer/consumer graph;
- complete 12-section cycle specification bodies;
- complete verbatim six I75 architectural laws;
- complete C17 machine contract and exact lifecycle schema;
- exact F28 operation list and full acceptance thresholds;
- supersession/deprecation history and canonical version policy.

## 8. Reconciliation protocol

When the original registry or source specification is located:

1. Record repository, path, branch, commit SHA and file version.
2. Compare each entry against this reconstruction.
3. Preserve the user's accepted decisions unless a newer explicit user decision supersedes them.
4. Record conflicts as discrepancies; never silently overwrite either source.
5. Promote a reconstructed field to VERIFIED only when supported by the canonical artifact.
6. Keep UNKNOWN fields explicit until evidence exists.
7. Generate the machine-readable registry only after the field schema and source precedence are agreed.

## 9. Immediate next steps

1. Locate the original Master Cycle Registry in other account repositories, branches or files.
2. Recover full specifications for C12, C13, C14, C16, C17, I74, I75 and F28.
3. Reconcile this snapshot and produce a machine-readable registry plus a human-readable change log.
4. Build the artifact ownership/interface matrix from verified inputs and outputs.
5. Only then revise PROD-024 and Quality Coverage architecture.

**Bottom line:** this file restores known accepted architecture to the repository without pretending that missing registry data has been recovered. The AAPS registry now has a traceable reconstruction baseline and explicit unknowns.