# GENESIS — Animation Production Standard v1.0

Status: proposed production standard for EP002 and subsequent episodes.
Scope: complete animated film production, not storyboard cards or an animatic.
Authority: this standard operationalizes the 35-step reference cycle supplied by the owner. It does not claim endorsement or proprietary procedures from any named studio.

## Non-negotiable product definition

An animatic is a story/timing approval artifact only. It is never a finished episode and never satisfies visual production or release acceptance.

A finished episode must contain edited, rendered animated shots in which approved characters visibly act, emote, move through space, and interact with other characters and/or story props. A slideshow, pan/zoom over still cards, static storyboard, or audio laid over still images fails acceptance regardless of duration, resolution, or codec.

## Production phases and mapped steps

### I. Pre-production
1. Concept / pitch: audience, premise, emotional promise, one-sentence logline.
2. Synopsis / treatment: complete story, character goals and arcs.
3. Script: locked dialogue, action, scene structure; dialogue timing measured from scratch performance.
4. Scratch voice: temporary performance recorded before shot timing is fixed.
5. Visual development: style frames, color script, mood and visual language.
6. Character design: approved model sheets, turnarounds, proportions, expressions, costume and identity invariants.
7. Environment / prop design: approved locations, layout logic, prop designs and interaction affordances.
8. Storyboard: shot-by-shot staging, screen direction, camera, composition and continuity.
9. Animatic: editable story reel with scratch audio, timing and editorial review; iterate until story works.
10. Shot list / timing sheets: unique shot IDs, frame ranges, camera, characters, dialogue/audio cues, assets, dependencies, owner, status and review links.
11. Story lock gate: no final shot production until script, storyboard, animatic and shot breakdown are approved. Changes after lock require impact analysis and revision record.

### II. Production
12. Modeling: production-ready character, environment and prop assets.
13. Surfacing / shading: materials, textures, palette and look-dev approval.
14. Rigging: body, face, deformation, controls and documented rig validation.
15. Scene assembly: modular scenes from approved versioned assets; non-destructive interchange where supported (USD or equivalent).
16. Layout / previs: camera, staging, scale, screen direction and blocking matched to the locked edit.
17. Animation blocking: readable key poses, acting beats, timing, spacing and interaction contacts.
18. Animation polish: arcs, weight, overlap, follow-through, facial acting, secondary action and cleanup.
19. Dailies / shot review: director review per shot and iteration; no implicit approval.
20. FX / simulation: water, bubbles, thin films, particles, cloth, hair and secondary motion as required by the shot.
21. Lighting: shot lighting aligned with color script and continuity.
22. Rendering: reproducible render settings, versioned passes, frame-range integrity and render-farm/local fallback.
23. 2D-specific clean-up / in-between / paint: required for hand-drawn or hybrid 2D shots; not a mandatory artificial step for pure 3D.

### III. Post-production
24. Compositing: render passes, integration, color, depth, effects and final image.
25. Editing: final shot assembly, pacing, transitions and picture lock.
26. Final voice / ADR: final performance recorded or approved against locked picture; preserve scratch/final track provenance.
27. Sound design: foley, ambience, impacts, transitions and sync.
28. Score: original music composed to picture and cue sheet.
29. Mix: dialogue intelligibility, music/effects balance, loudness and true-peak QC.
30. Subtitles / localization: timed, reviewed language tracks and delivery formats.
31. Mastering / QC: delivery masters, technical checks, content review and release approval.

### IV. Cross-cutting operating practices
32. Handoff contracts: every department transfer declares schema, file format, naming, frame range, frame rate, resolution, color space, asset versions, dependencies, validation and owner.
33. Non-linear dependency-aware work: departments may work concurrently only against versioned approved inputs; upstream changes trigger impact analysis and invalidation/re-review of affected downstream artifacts.
34. Editorial always-on: the editorial project and current cut exist from day one and are updated at every approved handoff.
35. Explicit gates: each phase and shot has evidence, reviewer, verdict, revision history and sign-off. Technical checks cannot impersonate human creative approval.

## Required shot state machine

`not_started → assets_ready → layout → blocking → polish → fx_lighting → render → comp → editorial_review → approved`

Any review may return a shot to the named prior state with findings. A shot cannot skip a state unless its technique makes that department genuinely inapplicable and the exception is recorded. `approved` requires review evidence and authorized sign-off. A render succeeding is not shot approval.

## Shot package contract

Each shot package must include:
- Stable episode/scene/shot ID and revision.
- Frame range, frame rate, resolution, aspect ratio and color-management settings.
- Script/storyboard/animatic references and editorial handles.
- Character, prop, environment, rig and style package IDs with immutable versions.
- Layout camera and continuity data (screen direction, eyelines, positions, contacts).
- Animation blocking and polished scene/source files, not only flattened preview frames.
- FX, lighting, render settings and pass manifest as applicable.
- Review playblast, reviewer notes, verdict and change history.
- Final composited shot, checksum and technical QC report.

## Animation acceptance checklist (per shot)

A shot fails if any applicable item is absent:
1. At least one actual animated performance/action is visible; static cards and camera moves over stills do not count.
2. Character identity, proportions, costume and style match the approved identity/style packages.
3. Poses, timing, spacing, arcs, weight and facial expression communicate the intended beat.
4. Character-to-character and character-to-prop interactions show readable contact, response and continuity where scripted.
5. Camera, screen direction, eyelines, scale and action continuity match the approved layout/storyboard.
6. No unintended pops, penetrations, foot sliding, broken deformation, frozen holds or missing frames.
7. FX and secondary motion support rather than obscure the action.
8. Lighting, compositing and color continuity meet the episode look.
9. Director review is recorded as approved; requested changes are closed.
10. Source scene, dependencies, render and QC evidence are reproducible.

## Episode release gate

Release requires all planned shots approved, final edit locked, final voice and audio mix approved, subtitles/localization checked, full-resolution master rendered, and automated plus human QC passed. Automated QC includes duration/frame count, dimensions, frame rate, codec/container, audio stream presence, black/frozen-frame and decode checks, loudness/true peak where applicable, subtitle timing and file integrity. Human QC checks story comprehension, child-appropriate clarity, character acting, interaction, continuity, sound and emotional finish.

A 260-second target is not a production assumption. Runtime is derived from the locked script, performed dialogue, action timing and editorial approval. Any runtime target is validated against the actual cut; never pad or truncate shots merely to hit a number.

## GENESIS automation responsibilities

The system may automatically: create shot tasks from the locked breakdown; resolve approved asset versions; validate handoff schemas; generate playblasts/renders; run technical QC; compare revisions; detect missing dependencies; prepare review packages; record findings; and reopen downstream work after upstream changes.

The system must not automatically: approve creative performance, invent missing source assets, claim a character is animated because an MP4 exists, override human sign-off, or release a film on technical checks alone.

## EP002 immediate production rule

EP002's existing card-based animatic and scene-one MP4 are editorial/previs evidence only. They do not pass the animation acceptance checklist. Next production work is a real character/prop animation shot from the approved EP002 storyboard: model/rig or approved 2D character asset → layout → blocking → polish → FX/lighting → render → comp → director review. Build and approve shots incrementally, then assemble the episode. Do not spend image-generation quota on decorative chat images; create production assets only as required by a concrete shot task.

## Traceability

The 35 numbered stages above map 1:1 to the owner's supplied reference list. Department-specific implementation may vary between 2D, 3D and hybrid production, but deliverables and gates remain explicit. Pixar, Blender Studio, Ghibli and other studios are reference inspirations, not asserted sources of proprietary workflow details.
