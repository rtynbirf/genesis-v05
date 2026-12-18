# GENESIS Character Animation Engine v1.0

Status: implementation baseline for EP002; first executable 2D cut-out shot renderer committed.
Purpose: produce authored character performance and physical interaction, not motion applied to a still card.

## Production principles adopted

1. **Editorial-first, shot-centric production.** Every shot inherits frame range, audio, camera and continuity from the edit/storyboard. A published playblast returns to the edit for review.
2. **Animation-ready assets.** A character enters animation only with a documented identity package, separated deformable parts/rig controls, tested pivots, and a technical validation. The current EP002 SVG source is a provisional layout drawing; it is not silently promoted to final character art.
3. **Performance before polish.** Work in passes: director intent and acting beats → blocking/key poses → spline/eased motion → polish/contact/overlap. Review blocking before expensive polish.
4. **Interaction is causal.** Contact has anticipation, reach, near-contact/contact, reaction, follow-through and recovery. The interacted prop responds in timing and space; independent decorative motion is not interaction.
5. **Publish/review/approve loop.** Every preview is versioned, has a QC report, returns to editorial, and records creative notes separately from technical QC.
6. **Non-destructive scene assembly.** Character, prop, set, camera and animation data remain separable and versioned. Adopt USD interchange when the production expands to interoperating 3D departments; do not add USD overhead to this first 2D cut-out prototype.
7. **Deterministic automation.** The same source assets, timing and renderer version must reproduce the same frame sequence and technical report.

## EP002 first shot prototype

Shot: `002-01-02` — Tim reaches toward the iridescent color patch; the bubble recoils and floats away.

Source: `assets/visual/ep002/S01_SH02_tim_reaches_color.svg`, dialogue `assets/audio/ep002/v02_s1_mira.wav`.

Renderer: `tools/render_ep002_character_shot.py`.

Animated channels:
- Tim body translation/lean.
- Head rotation (attention and reaction).
- Separated reaching arm rotation and extension.
- Bubble translation in response to near-contact.
- Soft contact ripple (no flash/strobe).

Output: 1280×720, 24 fps, 6-second shot, H.264/AAC MP4 plus FFprobe JSON report. GitHub Actions builds and archives the MP4/QC report. A successful CI render is technical evidence only; `creative_review` remains PENDING until the playblast is watched and accepted.

## Required next iteration

- Compare the provisional puppet geometry against the actual approved character model sheet and identity anchors. Resolve the conflicting model-sheet status in the index vs Character Bible before marking art CANON.
- Replace rough vector anatomy with separated production character artwork/rig while preserving stable pivots and identity.
- Add readable anticipation, finger/hand pose, eye-line, facial expression and secondary follow-through.
- Add the bubble's iridescent color-flow as continuous slow motion, never strobing.
- Publish preview into the edit, review at normal speed and frame-by-frame, log notes, revise, then approve.
- Reuse the validated rig for subsequent EP002 shots; do not redraw a new Tim for every shot.

## Acceptance

A shot is not accepted merely because MP4/FFprobe passes. It must show unmistakable character movement and a readable causal interaction, preserve identity/style, maintain continuity and safe staging, include synchronized audio, and receive recorded creative approval. Static images with camera zoom/pan fail.
