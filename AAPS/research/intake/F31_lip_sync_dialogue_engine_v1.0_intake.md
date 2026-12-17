# F31 — Lip Sync & Dialogue Engine v1.0 (intake record)

**Source artifact:** `AAPS_F31_LIPSYNC_DIALOGUE_ENGINE_v1.0_PROPOSED.md` from `GENESIS_RUMU_AAPS_working_pack_2026-12-17.zip`.
**Source archive SHA-256:** `ca6968f259066dada8650bd9cc61bf54739192d234abcc655bae7ab0352cada7`
**Source date:** 2026-12-17
**Status:** PROPOSED — candidate specification; NOT an approved Master Cycle Registry cycle.
**Authority:** no promotion to canonical or executable status is implied by this intake.

## Purpose and responsibility

Convert approved speech/audio and dialogue cues into reproducible character articulation synchronized to speech and aligned with approved acting and facial performance.

F31's narrow responsibility is:
- time alignment of approved dialogue and audio;
- phoneme/viseme annotation;
- lip, jaw and available tongue-control curves;
- coarticulation and transitions between visemes;
- mapping articulation to a specific facial rig;
- synchronization of lines, pauses and vocalizations;
- independent lip-sync validation.

F31 does not create the voice, approve dialogue text, invent emotion, or replace full facial acting.

## Reuse boundary — do not duplicate

The proposal explicitly delegates to existing mechanisms:
- **FE-014** — Facial Animation & Emotional Intelligence: Facial Performance Blueprint, emotion, gaze, facial acting, identity/style validation.
- **AU-015** — Audio Intelligence & Sound Design: Audio Production Blueprint, voice identity/rights, dialogue cues, recording/synthesis, editing and mix.
- **ACT-020** — Character Acting & Behavioral Intelligence: character goal, obstacle, behavioral strategy and performance beats.
- **CA-019** — Character Rigging & Performance Intelligence: Character Rig Profile, facial-rig interface, deformation and technical validation.
- **MO-013** — Motion Intelligence: head/body movement and temporal performance model.
- **I74/I75** — character and style identity.
- **C12/C13/C14** — composition, camera, temporal structure and approved animatic.

F31 is proposed as a narrow execution adapter between approved audio/dialogue and a facial rig, not a universal facial-animation system.

## Inputs stated by the proposal

Required:
1. Approved Audio Production Blueprint (AU-015).
2. Approved dialogue script and cue sheet.
3. Final or approved working audio track with sample rate and timebase.
4. Dialogue timing / transcript-alignment source.
5. Facial Performance Blueprint (FE-014).
6. Character Acting Blueprint (ACT-020), when acting intent is needed.
7. Character Rig Profile and facial-rig interface (CA-019).
8. Character Identity Package (I74).
9. Style Identity Package (I75).
10. Approved Animatic / timing markers (C14).
11. Shot Manifest and frame rate.

Optional: phoneme dictionary and pronunciation rules; language exceptions and proper names; reference performance; character-specific viseme calibration sheet; non-speech vocalizations; approved prior dialogue performances.

## Outputs stated by the proposal

- OUT-01 Approved Lip-Sync Package (primary).
- OUT-02 Dialogue Alignment.
- OUT-03 Phoneme Timeline.
- OUT-04 Viseme Timeline.
- OUT-05 Coarticulation Curves.
- OUT-06 Jaw/Lip/Tongue Curves.
- OUT-07 Rig Mapping Profile.
- OUT-08 Non-Speech Event Track.
- OUT-09 Lip-Sync Validation Report.
- OUT-10 Identity/Style Compliance Report.
- OUT-11 Technical Integrity Report.
- OUT-12 Approval Record.

## Process stated by the proposal

1. Input Validation.
2. Transcript Normalization (without changing the meaning of the line).
3. Forced Alignment against the actual audio.
4. Phoneme-to-Viseme Mapping; no assumed one-to-one mapping.
5. Coarticulation Planning.
6. Rig Adaptation through CA-019.
7. Performance Blend with approved FE-014 facial performance.
8. Acting Consistency Check against ACT-020 intent.
9. Curve Generation & Refinement.
10. Automated and visual Validation.
11. Human Approval by animator/director.

## Algorithmic constraints explicitly visible in the source

- Language and pronunciation are explicit parameters.
- A viseme is a visually distinguishable articulation, not a separate sound.
- Several phonemes may map to visually similar mouth shapes.
- Stylized characters may have character-specific viseme sets.
- Coarticulation must account for neighboring sounds; articulation must not be reduced to mechanical static-mouth switching.
- Emotional curves generally change more slowly than phoneme sequences.

## Specification structure

The source contains 16 numbered sections: identity; goal; responsibility/reuse; inputs; outputs; production process; algorithms/intelligence; prompts; acceptance criteria; test set; start conditions; escalation; state machine; Intelligence Loop; machine contract; architectural laws/control record. This intake record does not replace the complete source text.

## Integration decision

- Preserve **PROPOSED** status.
- Treat named mechanisms as candidate dependencies, not verified executable interfaces.
- Do not infer schemas, state transitions, mandatory-field validation rules or runtime authority beyond the source text.
- Before any MCR admission: compare against canonical C12/C13/C14/I74/I75 contracts; verify owners and interface schemas for FE-014/AU-015/ACT-020/CA-019/MO-013; define idempotency, provenance, timebase/frame-rate semantics, failure handling and human approval evidence; then obtain explicit architecture approval.
- No production execution or release authority is granted.
