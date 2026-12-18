# GENESIS Studio Animation Engine v1.0

This is the executable production contract for «А ПОЧЕМУ?». It adapts established studio practices; it does not claim to reproduce any studio's proprietary process.

## Integrated workflow

1. **Development:** creative brief, science/safety review, script lock.
2. **Visual development:** style guide, character/environment/prop sheets, color keys and canon approval.
3. **Story + editorial:** storyboard, shot list, recorded dialogue and animatic. Editorial remains active through final conform.
4. **Layout:** staging, camera, screen direction and backgrounds.
5. **Animation:** blocking, key poses, breakdowns, in-betweens, facial acting, secondary motion and lip sync.
6. **Backgrounds/lighting:** painted environments, lighting, look development and continuity.
7. **Compositing/render:** shot assembly, VFX, frame integrity and technical QC.
8. **Editorial + sound:** picture edit, dialogue edit, Foley/SFX, original music stems, final mix and captions.
9. **Mastering:** 16:9 master, platform derivatives, complete playback, measured runtime, QC, checksums and human sign-off.

## Shot-level production contract

Every shot keeps a stable ID across revisions and records its sequence, script beat, storyboard reference, character/environment/prop IDs, camera, frame duration, frame rate, audio cues, animation method, asset versions, source provenance, status and review history. A revision never overwrites its parent. Approval requires a review record; a revision request requires an issue and next action.

## Continuous feedback loops

- Story clarity, pacing or age comprehension returns to development/story.
- Character/model/palette drift returns to visual development.
- Staging, continuity or render failures return to layout/shot production.
- Runtime, rhythm, comprehension or performance returns to editorial/story.

Every loop creates a traceable issue. No silent fixes.

## QC, not just file validation

- **Visual:** identity, model conformity, silhouette, direction, camera, motion arcs, spacing/timing, facial performance, lip sync, backgrounds, color/exposure, flicker and render integrity.
- **Audio:** voice identity/performance, intelligibility, dialogue/music balance, true peak, integrated loudness, noise/clipping, phase, captions and rights/provenance.
- **Editorial:** comprehension, rhythm, transitions, continuity, hook and payoff.
- **Technical:** codec, resolution, frame rate, pixel aspect, sample rate, channel layout, AV sync, dropped/black/frozen frames and checksums.

## Runtime rule

EP001 target is 260 seconds. Duration is measured from the decoded/rendered master and decoded audio (for example with ffprobe); script arithmetic, cue sheets and stale QC reports are not runtime evidence. Video/audio duration must conform to the declared tolerance and be recorded against the exact master SHA-256.

## Evidence and authority

The engine validator checks this contract only. It does **not** certify that any scene has been animated, a mix has been heard, a master has been watched, or a human has approved it. Human sign-offs remain mandatory for science, child safety, director/editorial, sound mix and final master. Agent statements alone never create PASS.

## Run

```bash
python3 GENESIS/production/apo-chemu/validate_studio_animation_engine.py
```

Sources informing the workflow: Toon Boom's pipeline stages; Illumination Studios Paris' continuous Editorial role; Netflix Animation's cross-department production systems; Toei Animation's documented planning/production/editing handoffs. See links in the PR description.
