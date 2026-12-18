# AAPS-MI-018 — EP002 Live-Animation Runtime Gap Audit

**Date:** 2026-12-18  
**Status:** SOURCE-INSPECTED / GAP-CONFIRMED / IMPLEMENTATION-NOT-YET-VERIFIED  
**Scope:** GENESIS EP002 production mechanism, observed at source ref `a1170ad0e1bee976924f54631634ffb19d76a9c2`.  
**Purpose:** Separate a timed animatic assembled from still images from an animated scene containing acting characters and interactions. This audit does not change GENESIS gates, canon, source artifacts, or release status.

## 1. Finding

The existing EP002 media engine is a reproducible still-image/voice/audio assembly engine with camera motion and transitions. It is not yet a live character-animation engine.

Evidence inspected:

- `GENESIS/production/apo-chemu/scripts/real_video_engine.py` (blob `1f8374cbecaf01227fa12ba346e642a22591b69e`): ART generates/caches one image per configured art entry; ASSEMBLE loops a PNG with FFmpeg, applies `zoompan`, then crossfades segments. The segment source is `*_3840.png` (or the brand card). No character rig, pose/action track, articulated transform hierarchy, per-character animation curve, or interaction solver is present in this assembly path.
- `GENESIS/production/apo-chemu/PILOT_002_ANIMATIC_REPORT.md`: explicitly describes 11 keyframes across 8 scenes and a full timed animatic scratch.
- `GENESIS/production/apo-chemu/PILOT_002_ANIMATIC_TIMING.md`: enumerates 12 still-image segments and their camera zoom directions.
- `GENESIS/production/apo-chemu/assets/video/ep002/art/art_manifest.json`: image prompts and image hashes define cached keyframe inputs.
- `GENESIS/production/apo-chemu/assets/release/ep002/qc/agent_visual_qc.md`: visual QC evaluates a 12-frame contact sheet and explicitly defers minor generative defects to a future live-animation phase.
- `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md`: G6 input explicitly includes final animation. A G6 result derived only from still-image zoom/pan cannot, by itself, prove that requirement.

**Verdict:** the existence of an MP4, 260-second timing, audio synchronization, crossfades, camera zoom, and a passing still-frame QC do not prove animated character performance. The required live-animation acceptance is **UNKNOWN / NOT DEMONSTRATED** by the inspected assembly implementation.

## 2. What must be produced

A scene counts as animated only when the rendered evidence demonstrates visible, temporally coherent changes in character/object state—not merely a camera transform over an unchanged image.

The minimum runtime contract must support:

1. **Scene graph:** stable IDs for characters, props, environment, cameras, lights and effects; parent/child transforms; identity/canon references.
2. **Character performance:** rig or equivalent articulated representation; named controls/joints; pose states; interpolation; timing; facial expression and gaze where required.
3. **Action tracks:** timestamped actions with start/end, easing, constraints, interruptibility and provenance.
4. **Interaction tracks:** explicit actor/target/contact relationships; contact timing; object response; collision/attachment constraints; causal ordering.
5. **Camera and staging:** camera movement distinct from character movement; composition and mobile-safe framing constraints.
6. **Dialogue/performance sync:** phoneme/viseme or authored mouth-shape cues, gaze and gesture timing linked to the approved audio cue sheet without changing locked dialogue.
7. **Deterministic rendering:** pinned renderer/runtime, assets, parameters and seeds; reproducible frame sequence and per-shot hashes.
8. **Evidence:** per-shot frame samples/contact sheets, motion measurements, interaction assertions, audio sync checks, QC verdicts and artifact lineage.

The implementation may combine 2D cut-out, 3D rigs, procedural motion, simulation, hand-authored keyframes, generative assets, or other routes. These remain parallel candidates until bounded tests establish their suitability. No single method is mandated by this audit.

## 3. First bounded production experiment

Use one existing EP002 scene as the first real-scene pilot, without changing its screenplay, dialogue, scientific claims, safety constraints, visual canon or approved audio:

- **Scene 1:** Tim reaches toward the iridescent bubble; the bubble drifts and responds; Bublik peeks/reacts; Pixel tracks the highlight. This scene offers character acting, gaze, object motion and a clear interaction target.
- **Alternative scene:** Scene 3 flashlight on/off with visible adult-operated framing and changing film response. This tests a different route: physical/material response, light, timing and safety staging.

Generate at least two materially different implementation routes for the selected scene (for example, 2D articulated cut-out and 3D/procedural rig), render short comparable samples, and preserve both. Compare identity consistency, acting readability, interaction correctness, visual quality, render cost, revision cost, determinism and evidence completeness. Do not select a winner from a static review alone.

## 4. Acceptance contract for a live animated scene

A pilot can be marked **PASS** only when all applicable checks have machine-readable or reviewable evidence:

- At least one character performs a multi-pose action with visible articulated change across consecutive frames.
- At least one actor-to-object or character-to-character interaction has a declared target, contact/response interval and observable result.
- Character identity anchors remain within the approved model/canon tolerances across the shot.
- Camera movement is separately represented from actor/object movement.
- Dialogue, gesture, gaze and action timing are consistent with the locked cue sheet and storyboard intent.
- No unexplained teleportation, pose-card hold, broken contact, identity drift or frame discontinuity appears in the reviewed sequence.
- The output is a rendered video segment, not a storyboard, contact sheet, animatic card sequence or camera-only motion pass.
- Rebuild from the same pinned inputs reproduces the same frame hashes (or a declared deterministic tolerance with measured explanation).
- Independent visual QC inspects the actual sequence over time, not only a selected contact sheet.
- All source and output artifacts are linked by hashes and versioned manifests.

The number of animated seconds, motion-density thresholds and acceptable pixel tolerances must be calibrated on the pilot and recorded before they are used as universal thresholds. They must not be invented retroactively to force a PASS.

## 5. Existing mechanisms to reuse; duplication to avoid

- Reuse the existing episode contract, approved character bible/model sheets, wardrobe matrix, storyboard, audio cue sheet, art manifest, release packaging and QC reporting where their contracts fit.
- Reuse GENESIS as owner of episode artifacts and G0–G7 verdicts.
- Reuse COMMONS TaskGraph through the existing read-only AAPS adapter for dependency mathematics; do not create another generic DAG scheduler.
- Keep AAPS as an observer/planner until a separate execution contract and authority decision exist.
- Do not silently reinterpret the current EP002 G6 report or promote a still-image assembly to proof of character animation. Record any correction through the GENESIS-owned decision/gate process.

## 6. Next engineering tasks

1. Recover and inspect the existing rigging, scene, animation and rendering capabilities across GENESIS and the connected repository ecosystem before writing a second engine.
2. Define a versioned, renderer-neutral scene/action/interaction contract.
3. Implement a minimal adapter to the strongest existing runtime, or document a verified gap before creating a new runtime.
4. Produce the two bounded scene routes and comparable rendered samples.
5. Add temporal QC and deterministic replay checks.
6. Reconcile results with the GENESIS-owned G6 acceptance contract; do not mutate a gate from AAPS.

## 7. Explicit non-claims

This audit does not claim that EP002 is a completed animated cartoon, that a rig/animation runtime is absent from every repository, that either pilot route is superior, or that production execution is authorized. It records only the gap demonstrated by the inspected EP002 assembly path and defines the evidence needed to close it.
