# AAPS — Facial / Acting / Audio / Motion Ownership & Integration Contract v1.0

**Status:** PROPOSED — integration contract, not a cycle registration or production approval  
**Date:** 2026-12-19  
**Scope:** Reuse and coordinate existing mechanisms; do not create duplicate authorities.

## 1. Decision

Do not register F30 or F31 as canonical production cycles on the evidence currently available.

The reconstructed Master Cycle Registry (MCR) is explicitly partial. It lists F29 as PROPOSED NEXT and does not contain an accepted F30 or F31 entry. The research mechanisms FE-014, AU-015, ACT-020, CA-019 and MO-013 are reusable capability dossiers, not proof that a new production-cycle ID has been approved.

Therefore:
- F30 is not an authoritative cycle ID in this contract.
- F31 remains PROPOSED and must not be presented as registered.
- Existing mechanism identifiers remain their own owners.
- The integration described below is a proposed interface/coordination layer, subject to reconciliation with the complete canonical MCR and source specifications.

## 2. Ownership map

| Existing mechanism | Owns | Must not take over |
|---|---|---|
| ACT-020 Character Acting & Behavioral Intelligence | Character intention, objective, obstacle, strategy, acting beats and behavioral choices | Facial rig mechanics, audio production, phoneme alignment |
| FE-014 Facial Animation & Emotional Intelligence | Facial performance blueprint, emotional expression, gaze, blink, facial acting and identity/style validation | Dialogue authorship, voice production, phoneme-to-audio alignment |
| CA-019 Character Rigging & Performance Intelligence | Character rig profile, facial control interface, deformation capabilities and rig technical validation | Emotional intent or dialogue timing |
| MO-013 Motion Intelligence | Body/head motion, temporal performance model and motion constraints | Facial identity ownership or audio timing authority |
| AU-015 Audio Intelligence & Sound Design | Audio production blueprint, voice/audio assets, dialogue cues, recording/synthesis permissions, editing and mix | Character acting intent or facial-rig control curves |
| I74 Character Identity | Immutable character identity and allowed variations | Style or performance ownership |
| I75 Style Identity | Versioned visual style identity and compliance constraints | Character identity or acting intent |
| C14 Storyboard & Animatic | Approved temporal/spatial dramatic structure and timing markers | Final dialogue-audio alignment or rig animation |
| F28 Layout & Scene Blocking | Spatial layout, placement, blocking and continuity handoff | Acting, facial or audio ownership |

This table is an integration proposal grounded in the recovered mechanism descriptions. Exact schemas and field-level ownership must be reconciled with each canonical source document before implementation is declared complete.

## 3. Proposed composition: no new universal engine

The integrated capability is a coordinated graph of existing owners:

1. ACT-020 produces approved acting intent and performance beats.
2. AU-015 produces approved audio assets, dialogue cues and audio timebase.
3. FE-014 produces facial performance intent and expression/gaze constraints.
4. CA-019 exposes the rig profile and supported control interface.
5. MO-013 supplies head/body motion and timing constraints.
6. I74/I75 supply immutable identity and style constraints.
7. A narrow lip-sync adapter may map verified audio alignment to supported rig controls, but only if the MCR reconciliation confirms a real gap and authorizes an owner.

These branches can execute in parallel after their own inputs are ready. A join/validation step checks consistency; it does not force a universal linear pipeline.

## 4. Data contracts at the boundaries

All payloads must be versioned and carry provenance. The following are logical contract fields, not claims about existing JSON schemas.

### Acting intent → facial performance
- character_id
- scene_id / shot_id
- acting_beat_id
- intent / objective / obstacle
- emotional_transition (time-bounded)
- source_version
- approval_state

### Audio → lip-sync adapter
- audio_asset_id and content_hash
- sample_rate, channel_layout and timebase
- dialogue_cue_id
- transcript_version and language
- phoneme_alignment with source/confidence
- non_speech_vocalization events
- timing_origin and offset
- approval_state

### Rig → execution adapter
- character_id and rig_version
- supported_control_ids
- control_semantics and valid ranges
- coordinate/time conventions
- calibration asset/version
- unsupported-control behavior

### Motion ↔ facial performance
- shot_id and frame_rate
- head_transform / head_motion reference
- facial performance time range
- synchronization origin
- constraint and collision/occlusion notes
- source_version

### Validation → production handoff
- artifact_id and content_hash
- input artifact IDs + versions
- validator name/version
- test case IDs and results
- defects and severity
- evidence references
- verdict: PASS / FAIL / UNKNOWN / BLOCKED
- approval identity and timestamp, when applicable

## 5. Critical semantic rules

1. Emotional intent is not inferred solely from phonemes or audio energy.
2. Audio timing is authoritative for synchronization only when the audio asset and its timebase are identified and approved.
3. Phoneme-to-viseme mapping is many-to-many and language/character/rig dependent; no one-to-one assumption.
4. Non-speech vocalizations are represented as explicit events.
5. A facial performance may exist without dialogue; lip-sync is not a prerequisite for all facial animation.
6. Rig capability limits constrain execution but do not redefine acting intent.
7. Head/body motion and facial performance remain independently versioned and are synchronized by explicit time references.
8. Identity and style checks remain separate; an aggregate score cannot hide a critical identity/style failure.
9. Every manual correction is versioned and tied to frame/timecode evidence.
10. No downstream artifact is APPROVED merely because its input was transmitted or generated.
11. No source contract or upstream approved artifact is silently mutated.
12. Multiple alternative solvers may coexist behind the same contract; selection requires comparative evidence, not institutional preference.

## 6. Parallel execution and join conditions

Parallelizable after prerequisites:
- acting-intent analysis (ACT-020);
- audio preparation and cue extraction (AU-015);
- facial performance planning (FE-014);
- rig capability inspection (CA-019);
- motion analysis (MO-013);
- identity/style constraint loading (I74/I75).

Join conditions:
- same character and shot identity;
- compatible source versions;
- explicit timebase conversion;
- rig controls exist and are calibrated;
- no unresolved critical identity/style/acting/audio conflicts;
- provenance and evidence complete.

A failed branch blocks only dependent outputs. Independent branches remain usable and are not discarded.

## 7. Minimum contract tests

| ID | Test | Expected |
|---|---|---|
| FAC-CT-001 | Missing character identity version | BLOCKED |
| FAC-CT-002 | Rig does not expose requested control | FAIL or explicit unsupported-control fallback; never silently drop |
| FAC-CT-003 | Audio sample rate/timebase absent | BLOCKED |
| FAC-CT-004 | Audio asset hash changes after alignment | Alignment invalidated; revalidation required |
| FAC-CT-005 | Acting intent changes but audio is unchanged | Recompute affected facial performance only |
| FAC-CT-006 | Dialogue absent | Facial performance remains valid; lip-sync branch not required |
| FAC-CT-007 | Non-speech vocalization present | Explicit event aligned to audio |
| FAC-CT-008 | Phoneme maps to multiple visemes | Weighted/temporal mapping accepted; no one-to-one assumption |
| FAC-CT-009 | Identity critical feature fails | FAIL regardless of aggregate score |
| FAC-CT-010 | Style critical axis fails | FAIL independently of identity score |
| FAC-CT-011 | Head-motion timing offset changes | Re-evaluate synchronization and affected frames |
| FAC-CT-012 | Upstream artifact version changes | Impact analysis invalidates only dependent outputs |
| FAC-CT-013 | Two solver implementations produce candidates | Compare using identical fixtures and report evidence |
| FAC-CT-014 | Evidence reference missing | UNKNOWN / BLOCKED, never PASS |
| FAC-CT-015 | Manual correction made | New version and timecode evidence required |

## 8. Required implementation sequence

1. Recover and pin the canonical source files for all five mechanism dossiers and I74/I75/C14/F28.
2. Recover the complete MCR and reconcile cycle IDs/statuses; retain unknowns.
3. Extract actual schemas and existing validators from source; replace logical field proposals above with canonical fields where available.
4. Implement contract validators and fixtures without creating a duplicate orchestrator.
5. Run positive, negative, version-drift and partial-failure tests.
6. Integrate with the existing production orchestration only after ownership and schema compatibility are proven.
7. Propose a new production cycle only if a documented capability gap remains and the registry authority approves it.

## 9. Acceptance and evidence

This document alone does not establish:
- that any adapter is implemented;
- that any existing dossier is approved or executable;
- that F29/F30/F31 are registered;
- that tests have passed;
- that production output is ready.

Acceptance requires source-pinned contracts, executable tests on the exact commit, test output, artifact hashes and explicit status. Missing evidence remains UNKNOWN.

## 10. Provenance

Primary recovered baseline:
- `AAPS/registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md` — partial reconstruction; explicitly not the complete canonical MCR.
- Research dossier extracts in the project working record for FE-014, AU-015, ACT-020, CA-019 and MO-013.
- Existing F31 proposal text is treated as a candidate, not as registry authority.

**Decision:** reuse first, adapt second, create only for a demonstrated gap. Preserve parallel alternatives. One owner per responsibility; shared contracts, not duplicated engines.


## 11. Additional registry reconciliation discovered on 2026-12-19

The parent branch also contains `AAPS/registry/authored_cycle_contract_registry.v1.0.0.json`, explicitly labelled `CANONICAL_AUTHORED_BASELINE` (as of 2026-12-18). Its machine-readable registry contains exactly eight authored entries: C12, C13, C14, C16, C17, I74, I75 and F28. It does not contain F29, F30, F31, FE-014, AU-015, ACT-020, CA-019 or MO-013 as production-cycle registrations. The associated schema fixes this eight-entry set and keeps `production_enabled: false`.

This is distinct from the historical partial MCR reconstruction in Section 10. The two artifacts have different provenance and must not be conflated:
- the recovery snapshot records partial historical decisions and explicitly marks unknowns;
- the authored registry is the current authored design baseline for eight cycle contracts, not a recovered full historical registry;
- the mechanism dossiers are capability/research records and are not thereby production-cycle registrations.

**Consequence:** no F29/F30/F31 registration or production activation is implied by this integration contract. Any future extension of the authored registry requires a deliberate versioned registry change, schema update, validator/test update, dependency review and explicit production activation evidence. The existing eight-cycle validator is not to be weakened or silently expanded to make a new ID pass.
