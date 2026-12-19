# I67 Candidate — Continuity Control & State Coherence

**Version:** 0.1.0  
**Status:** RESEARCH_CANDIDATE / NOT_CANONICAL / NO_EXECUTION_AUTHORITY  
**Workstream:** AAPS research  
**Decision boundary:** this dossier does not create or accept a production cycle and does not amend the Master Cycle Registry.

## 1. Why this work is opened

The preceding production notes identify continuity as a cross-shot concern after character, FX, lighting, rendering and compositing. The currently available AAPS repository evidence is narrower:

- the canonical Master Cycle Registry has not been located;
- the machine-readable registry is explicitly a non-canonical reconstruction;
- F28 is only `REGISTERED_REPORTED`;
- F29 is only `PROPOSED`;
- the reconstructed registry does not contain I67;
- MO-013 already researches motion continuity and lists continuity constraints in the Motion Blueprint.

Therefore, the name **I67** is retained only as a source-reported candidate label. This document does not assert that I67 is an accepted cycle, that F39 is canonically established, or that a new continuity engine should duplicate an existing owner.

## 2. Research question

How can a production system detect, explain and route continuity violations across assets, frames, shots, sequences and episodes while preserving upstream creative decisions and the provenance of every observation?

The desired capability is not a checklist. It is a state-coherence mechanism that compares what the current production state claims with what its versioned artifacts and visual evidence actually show.

## 3. Continuity domains

Continuity is multidimensional. A single score must not conceal a critical defect.

| Domain | State to compare | Example violation |
|---|---|---|
| Identity | Character, prop and environment identity; immutable features | Character appearance changes between shots |
| Spatial | Position, orientation, scale, coordinate frame | Prop jumps or character crosses an impossible boundary |
| Temporal | Frame ranges, event order, duration, causal order | An action completes before its initiating event |
| Motion | Pose, trajectory, velocity, contact, screen direction | Foot sliding, broken movement arc, reversed screen direction |
| Object state | Prop ownership, grip, damage, fill, open/closed state | Object changes hand or state without an event |
| Appearance | Wardrobe, materials, palette, dirt/wetness, FX state | Clothing or material state resets between cuts |
| Lighting | Key/fill direction, exposure, color temperature, shadow logic | Unmotivated lighting discontinuity |
| Camera/edit | Screen geography, lens, framing, cut relation | Eyeline or axis violation without editorial intent |
| Narrative/semantic | Knowledge, intention, emotional state, cause/effect | Character reacts to information not yet received |
| Audio/visual | Dialogue, action, sound event and timing relation | Sound/action mismatch or dialogue precedes visible cause |

Each domain has its own tolerance model. Exact equality is appropriate for IDs and immutable identity fields; numeric tolerances are appropriate for measured transforms; semantic and artistic judgments require explicit evidence and, where needed, human review.

## 4. Core model: Continuity State Snapshot

A snapshot is a versioned, time-bounded observation of a production entity.

Required fields:

- `snapshot_id`, `schema_version`, `project_id`;
- `entity_id`, `entity_type`, `shot_id`, optional `sequence_id` and `episode_id`;
- `timebase`, `frame_start`, `frame_end`, `sampled_frames`;
- `coordinate_system`, `units`, `camera_id`;
- `state_claims`: typed identity, transform, pose, prop, appearance, lighting and semantic facts;
- `source_artifact_refs`: immutable artifact IDs, versions and content digests;
- `observation_method`: authored metadata, scene query, image/video analysis or human annotation;
- `confidence` and `uncertainty` per claim, not only one global confidence;
- `created_at`, `producer`, `tool_version`, `provenance`.

A snapshot is an observation, not an approval. A generated or inferred claim must never be silently promoted to an authoritative production fact.

## 5. Continuity Relation Graph

The proposed graph contains typed nodes and typed, provenance-labelled relations.

### Nodes

- Entity: character, prop, environment, camera, light, FX or audio event.
- Artifact: scene, rig, animation, render, comp, audio or manifest.
- Snapshot: time-bounded state observation.
- Event: entrance, exit, pickup, release, transfer, impact, cut, lighting change or other state transition.
- Constraint: invariant or bounded relation.
- Finding: detected discrepancy with evidence.
- Decision: accepted exception, correction request or escalation.

### Relations

- `DERIVED_FROM`: artifact/snapshot provenance;
- `PRECEDES` / `FOLLOWS`: temporal relation;
- `CONTINUES_AS`: entity continuity across shots;
- `TRANSFORMS_TO`: justified state transition;
- `CONSTRAINED_BY`: invariant or tolerance;
- `OBSERVED_IN`: visual or technical evidence location;
- `CONFLICTS_WITH`: incompatible claims;
- `RESOLVED_BY`: explicit correction or approved exception.

Edges are typed and carry source references. A graph edge is not executable merely because it exists.

## 6. Proposed algorithm

### 6.1 Collect

Read existing manifests, scene metadata, animation curves, camera data, render metadata, audio timing and human annotations through read-only adapters. Do not copy or replace source artifacts.

### 6.2 Normalize

Normalize timebases, coordinate systems, units, entity identifiers and version references. If conversion is ambiguous, mark the comparison `UNKNOWN`; never guess.

### 6.3 Build state snapshots

Create snapshots at relevant events and sample points. Prefer event boundaries and contact points over arbitrary dense sampling. Preserve source frame/time references.

### 6.4 Select comparisons

Construct comparison pairs from explicit continuity relations: adjacent shots, same entity across cuts, repeated assets, linked events and upstream/downstream artifact versions. Avoid comparing unrelated entities merely because their names resemble one another.

### 6.5 Evaluate constraints

For each domain:
1. apply exact invariants;
2. apply declared numeric tolerances;
3. evaluate temporal and causal order;
4. run motion/contact checks where data exists;
5. run visual or semantic analysis only as an observation channel;
6. attach evidence and uncertainty to each finding.

### 6.6 Classify findings

- `PASS`: constraint evaluated with sufficient evidence and no violation.
- `FAIL`: a declared constraint is demonstrably violated.
- `UNKNOWN`: insufficient or ambiguous evidence.
- `NOT_APPLICABLE`: constraint does not apply to this entity or transition.
- `BLOCKED`: required input, tool or upstream approval is unavailable.

Do not turn UNKNOWN into PASS. Do not average away critical FAIL findings.

### 6.7 Route and repair

A finding is routed to the owner of the source decision:
- identity → I74 candidate owner;
- style → I75 candidate owner;
- composition/camera → C12/C13;
- timing/animatic → C14;
- layout/blocking → F28 (reported, not canonically verified);
- motion → Motion Intelligence / MO-013 candidate;
- lighting/render/compositing → the relevant existing owner, after registry reconciliation.

The continuity mechanism may propose a local repair only when the source owner and change boundary are known. Otherwise it emits a finding and escalation package. It must not rewrite upstream artifacts.

### 6.8 Re-evaluate

After a repair, recompute only affected comparisons, then run a full impacted-neighborhood check. Preserve the before/after snapshots, decision, source versions and evidence.

## 7. Finding contract

Each finding should contain:

```json
{
  "finding_id": "CONT-FIND-...",
  "domain": "SPATIAL",
  "severity": "CRITICAL",
  "status": "FAIL",
  "entities": ["CHAR-...", "PROP-..."],
  "artifacts": [
    {"artifact_id": "...", "version": "...", "sha256": "..."}
  ],
  "time_location": {
    "shot_id": "...",
    "frame_start": 120,
    "frame_end": 128
  },
  "constraint_id": "PROP_STATE_CONTINUITY",
  "expected": {"holder": "CHAR-A"},
  "observed": {"holder": "CHAR-B"},
  "evidence_refs": ["..."],
  "confidence": 0.98,
  "uncertainty": [],
  "owner": "UNRESOLVED_PENDING_MCR",
  "recommended_action": "REVIEW_STATE_TRANSITION",
  "execution_authority": "NONE"
}
```

The example is illustrative, not a real finding or a claim that the system has run.

## 8. Independence and reuse boundaries

Do not build duplicate systems for capabilities that already have owners.

- Reuse the GENESIS artifact/evidence snapshot and fingerprint mechanisms for provenance and file integrity.
- Reuse COMMONS TaskGraph only for dependency validation and graph mathematics; its current AAPS adapter is read-only and does not execute production.
- Reuse MO-013 concepts for motion intent, trajectories, timing, contacts and motion continuity.
- Reuse the existing identity/style ownership boundaries for I74/I75.
- Keep image/video model output as evidence-bearing observations, never as sole authority for identity, scientific correctness or final approval.

No production adapter is authorized by this dossier.

## 9. Failure modes and safeguards

| Failure mode | Safeguard |
|---|---|
| Wrong entity matching | Stable IDs, explicit aliases and human review on ambiguity |
| Timebase mismatch | Explicit timebase conversion record; otherwise UNKNOWN |
| Coordinate mismatch | Explicit transform chain and units |
| False visual detection | Evidence + confidence + uncertainty; never auto-approve |
| Missing frame/asset | BLOCKED, not PASS |
| Stale cache | Include source blob/version digests and invalidate on change |
| False positive from intentional cut | Explicit approved transition/exception |
| Overzealous auto-repair | Read-only default; owner-bound repair contract |
| Hidden critical defect under aggregate score | Per-domain gates and critical-finding veto |
| Circular provenance | Acyclic derivation validation and immutable source refs |

## 10. Validation plan

### Unit-level

- exact identity invariant;
- numeric transform tolerance;
- timebase conversion;
- missing source reference;
- stale artifact digest;
- event ordering;
- intentional transition exception;
- uncertainty propagation.

### Integration-level

- compare two shots sharing a character and prop;
- compare adjacent motion clips across a cut;
- detect an unjustified prop-state transition;
- detect camera-axis/screen-direction change;
- detect an animation source change invalidating downstream snapshots;
- verify that repair rechecks the affected neighborhood.

### Adversarial cases

- same display name, different entity IDs;
- same entity ID, incompatible project scope;
- frame rate change;
- variable frame rate source;
- retimed clip;
- mirrored coordinate system;
- hidden/off-screen object;
- intentional match cut;
- low-confidence visual observation;
- incomplete upstream approval.

No PASS claim is made until executable tests run against pinned, real artifacts.

## 11. Acceptance criteria for a future implementation

1. Every finding has a reproducible source locator and source digest.
2. Every comparison states the timebase, coordinate system and tolerance used.
3. UNKNOWN and BLOCKED remain distinct from PASS.
4. Critical findings cannot be masked by an aggregate score.
5. The system never mutates upstream artifacts in read-only mode.
6. Intentional continuity breaks require an explicit, versioned decision.
7. A repair invalidates and rechecks all dependent snapshots.
8. A clean run is reproducible from the same pinned inputs.
9. Existing GENESIS/COMMONS mechanisms are reused rather than duplicated.
10. No production authority is inferred from this research document.

## 12. Open questions

- Locate the original canonical Master Cycle Registry and verify whether I67 exists, its exact name, status, ordering and dependencies.
- Establish whether continuity ownership is a standalone cycle, a shared service, or a set of checks owned by existing cycles.
- Reconcile F28–F39 claims against source documents and real artifacts before treating them as canonical.
- Identify the actual authoritative producers for lighting, rendering, compositing and final-shot acceptance.
- Determine which state claims can be extracted reliably from current scene/asset formats.
- Define per-project tolerance profiles without hard-coding one animation style.

## 13. Current disposition

**RESEARCH_CANDIDATE — NOT ACCEPTED — NOT IMPLEMENTED — NOT INTEGRATED.**

This is a structured proposal for reconciliation and experimentation. It does not add I67 to the canonical registry, does not create an executable production stage, and does not change existing production files.

## 14. Next evidence-producing action

After the original MCR and source owners are located:
1. reconcile the I67 label and ownership;
2. select one real two-shot sequence with stable entity IDs;
3. produce read-only state snapshots from existing artifacts;
4. run the comparison algorithm on that sequence;
5. inspect every finding against source frames;
6. decide whether a standalone cycle is justified or whether the checks belong inside existing owners.
