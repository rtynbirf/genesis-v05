# AAPS-MI-017 — F31 Interface Contract Gap Analysis

**Date:** 2026-12-17  
**Input:** uploaded `GENESIS_RUMU_AAPS_working_pack_2026-12-17.zip`; F31 proposal v1.0; current AAPS provider research dossiers and cycle recovery records  
**Status:** source-grounded interface assessment; no implementation or MCR promotion  
**Branch:** `aaps/source-search-reconciled-current-main-2026-12-17`

## 1. Decision

F31 is a useful, bounded proposal for a lip-sync execution adapter. It must remain **PROPOSED**. The proposal's own machine contract says `registry_status: PROPOSED`, while its runtime `status: REGISTERED` is an internal proposed-cycle state, not evidence of MCR registration or production authorization.

The listed provider mechanisms (AU-015, FE-014, ACT-020, CA-019, MO-013, I74, I75 and C14) are not yet a set of approved, versioned runtime contracts. Most AAPS provider documents inspected here explicitly identify themselves as PROPOSED research dossiers; I74/I75 are chat-recovered/reconstructed dossiers whose original schemas remain unavailable. Therefore F31 cannot safely be implemented as a connected production cycle yet.

## 2. Source-grounded F31 boundary

F31's stated responsibility is limited to:
- aligning approved dialogue/audio to the actual audio timebase;
- phoneme and viseme timelines;
- coarticulation;
- mapping abstract visemes to a character-specific facial rig;
- blending articulation with already-approved facial performance;
- generating editable jaw/lip/tongue curves;
- validating lip-sync and recording human approval.

F31 explicitly does not create or replace voice assets, approve dialogue text, invent emotion, own facial acting, or change character/style identity. Preserve this boundary.

## 3. Provider contract readiness

| Provider | Source inspected | F31 expects | Evidence/readiness | Required contract before implementation |
|---|---|---|---|---|
| AU-015 | `research/AU-015_audio_intelligence_sound_design.md` | Approved Audio Production Blueprint, approved dialogue/cue sheet, audio asset, sample rate/timebase, transcript alignment, language profile | PROPOSED research dossier; not an approved runtime schema | Define immutable audio asset/version/hash, transcript/cue schema, timebase units, language/pronunciation metadata, rights/approval state and alignment provenance |
| FE-014 | `research/FE-014_facial_animation_emotional_intelligence.md` | Facial Performance Blueprint, expression/gaze/facial acting and non-speech performance | PROPOSED research dossier; explicitly treats lip-sync as one part of facial performance | Define rig-neutral facial performance channels, ownership of visemes vs expression/gaze, time representation, blend precedence and conflict response |
| ACT-020 | `research/ACT-020_character_acting_behavioral_intelligence.md` | Character Acting Blueprint and performance intent/beats | PROPOSED research dossier | Define stable action/intent/performance-beat identifiers and temporal handoff; specify that F31 cannot rewrite acting intent |
| CA-019 | `research/CA-019_character_rigging_performance_intelligence.md` | Character Rig Profile and facial rig interface | PROPOSED research dossier; positions rig contract/deformation/control design as its domain | Define versioned rig profile, control identifiers, units/ranges, coordinate conventions, supported articulators, deformation limits and validation API |
| MO-013 | `research/MO-013_motion_intelligence.md` | Head/body movement timing and motion coordination | PROPOSED research dossier; Motion Blueprint is a proposed artifact | Define frame/timebase conventions, head-motion channels, retiming policy and collision/precedence with FE-014 facial performance |
| I74 | `cycles/I74_character_identity_recovery_dossier.md` | Character Identity Package/version | ACCEPTED/LOCKED is chat-recovered; original schema and thresholds UNKNOWN | Recover authoritative package schema, immutable-feature identifiers, criticality enum, allowed-variation schema and version/change protocol |
| I75 | `cycles/I75_style_identity_recovery_dossier.md` | Style Identity Package/version | ACCEPTED/LOCKED is chat-recovered; original schema, thresholds and six verbatim laws UNKNOWN | Recover authoritative style package schema, axes, forbidden deviations, critical thresholds and recalibration/version protocol |
| C14 | `cycles/C14_storyboard_animatic_recovery_dossier.md` | Approved animatic/timing markers, shot manifest and frame rate | Recovered scope only; full original contract UNKNOWN | Recover exact shot/timecode/frame-rate schema, timing marker semantics, revision/impact rules and approval evidence |

## 4. F31 proposal completeness — what is present

The source proposal provides:
- 12 required input categories and additional optional references;
- 12 output artifacts;
- an 11-step process from input validation through human approval;
- phoneme/viseme and coarticulation principles;
- explicit non-speech vocalization handling;
- 12 acceptance conditions;
- a 10-case language test set;
- launch conditions and escalation ownership;
- a proposed state machine;
- an Intelligence Loop with protected upstream identity/voice/dialogue decisions;
- a JSON-like machine contract;
- 12 proposed architectural laws.

These are proposal contents, not verified provider contracts. The numeric synchronization tolerance is intentionally left for calibration on an approved test set; no universal millisecond threshold is invented.

## 5. Contract gaps internal to F31

Before implementation, F31 itself needs:
1. A normative schema (JSON Schema or equivalent) for input/output package envelopes; current example is illustrative JSON with null placeholders.
2. Explicit timebase representation and conversion rules between audio samples, seconds, frames and timecode.
3. Language/phoneme inventory versioning and pronunciation exception policy.
4. Viseme-set versioning and character-specific calibration provenance.
5. Rig mapping schema, units, control bounds and unsupported-control fallback.
6. Blend/precedence contract with FE-014 facial expression and gaze channels.
7. Deterministic validation evidence format, including exact word/phoneme/frame/control references.
8. State transition guards, retry/recovery semantics and approval identity/evidence schema.
9. Immutable lineage from source audio, transcript, rig, identity/style packages and shot manifest to every generated curve.
10. Explicit distinction between automatic validation PASS and human approval.

## 6. Reuse-first architecture decision

Do not build a second audio engine, facial acting engine, character acting engine, rigging system, motion engine or identity manager inside F31. F31 may only consume versioned outputs from those owners and provide the narrow articulation/alignment execution layer that is not already owned elsewhere.

A dependency name in the F31 proposal is not proof of an executable integration. No runtime edge is registered by this assessment.

## 7. Recommended sequence

1. Recover or approve provider contracts independently, beginning with AU-015 audio/timebase and CA-019 facial-rig interface.
2. Define FE-014/F31 ownership boundary for facial channels and blend order.
3. Recover I74/I75 schemas and the C14 timing/shot contract.
4. Publish F31's normative envelope schema and test fixtures.
5. Run isolated offline tests against synthetic/test assets; do not connect production assets.
6. Conduct human review and architecture approval before any MCR promotion.

## 8. Acceptance and safety boundary

- F31 remains PROPOSED.
- No production consumer, scheduler, DAG edge or execution permission is created.
- No voice, dialogue, identity, style or acting source is mutated.
- No production run, release approval, PR merge or MCR promotion is authorized.
- Every unresolved provider schema remains UNKNOWN, not inferred.

**Verdict:** the proposal is sufficiently detailed to drive interface-contract work, but not sufficiently grounded to implement as an integrated production cycle. The next valuable work is contract definition and evidence recovery at the provider boundaries, not writing a lip-sync runtime prematurely.
