# GENESIS × «А ПОЧЕМУ?» — VISUAL BIBLE

Version 1.0.0 · Production specification draft  
Status: visual direction OPEN pending reference collection and representative style test.

## 1. Purpose and authority

This document defines the repeatable visual system for the GENESIS children's research series: characters, environments, props, scientific visualisations, camera, colour, light, motion and delivery. It is a production contract, not a claim that final artwork already exists.

Authority order:
1. Approved, versioned project assets and signed-off decisions.
2. This Visual Bible and the Character Bible.
3. Episode-specific boards and art briefs.
4. Individual prompts, drafts and generated images.

A lower-level asset must never silently override an approved higher-level reference. If a design conflict appears, log it and request an explicit decision.

## 2. Creative promise

The visual world should make a child feel: “I can look closer, ask a question, and discover something real.” Wonder comes from clear visual storytelling, scale changes, expressive character performance and evidence—not visual noise or exaggerated claims.

Core principles:
- One dominant visual idea per shot.
- Show before explaining.
- Make the important action readable on a small phone screen.
- Keep scientific models visibly distinct from literal reality.
- Preserve character identity across every tool, artist and platform.
- Use visual humour without humiliating a character or confusing the science.

## 3. What is locked and what remains open

**Locked by existing written material:** five named recurring characters (Tim, Mira, Beep, Pixel the cat, Bublik the puppy); curious, evidence-led tone; child-friendly visual storytelling; short-form and 3–5 minute episode intent.

**Not yet approved:** animation medium, rendering style, line treatment, exact palettes, character proportions, environment design, camera/lens conventions, frame rate, aspect ratio, delivery resolution, typography, music identity and production software.

Do not invent these as established facts. Select them through a comparative style test and record the approved values in a versioned decision log.

## 4. Style exploration and selection gate

Prepare three materially different styleframes for the same representative scene:
- A: graphic 2D with clean shapes and restrained texture;
- B: dimensional stylised 3D with soft materials and expressive lighting;
- C: hybrid 2D/3D with graphic characters and dimensional scientific environments.

These are options for evaluation, not pre-approved styles. Compare:
- character recognisability and emotional readability;
- clarity of the scientific phenomenon;
- visual appeal at mobile size;
- repeatability across 10 episodes;
- asset reuse and revision cost;
- accessibility, rendering time and production capacity;
- ability to show microscopic, everyday and cosmic scales coherently.

Test one character close-up, one group shot, one natural environment, one abstract scientific visualisation and one fast action shot. Lock a style only after a timed animatic and representative production test demonstrate that the look is repeatable and affordable.

## 5. Colour system

Create named semantic palette tokens after style selection:
- character identity colours;
- environment base colours;
- focus/accent colour;
- scientific evidence colours;
- warning/safety colours;
- text and accessibility contrast colours.

Rules:
- Colour must not be the only carrier of meaning; pair it with shape, label, motion or sound.
- Maintain readable foreground/background contrast.
- Avoid assigning the same high-salience accent to competing subjects in one shot.
- Episode colour scripts may change mood, but may not recolour canonical character features.
- Record swatches in machine-readable format (HEX plus colour-space note) and include approved reference images.

## 6. Lighting and materials

Lighting should direct attention and support mood, never obscure the evidence. Define key/fill/rim conventions, shadow softness, highlight behaviour and exposure range only after the medium is selected.

Material rules must distinguish physical properties that matter to the story: transparent soap film, water, glass, metal, leaf surfaces, ice, clouds and skin/fur. Stylisation is welcome, but do not imply a material property that contradicts the explanation.

Effects such as glow, sparkle, motion blur, particles and depth of field are accents. They must not cover the critical phenomenon or make an invisible process appear directly observed.

## 7. Environments and world design

Build reusable environment families rather than one-off decorative backgrounds:
- home/workshop: safe, supervised everyday exploration;
- outdoor nature: plants, water, sky, soil and habitats;
- close-up/micro world: explicitly modelled scale transitions;
- scientific imagination spaces: visual metaphors and explanatory diagrams;
- cosmic/planetary spaces: scale, distance and uncertainty handled honestly.

Each recurring environment needs: establishing view, layout map, camera-safe zones, lighting guide, palette, reusable props, scale references and continuity notes. Keep backgrounds quiet where dialogue or an experiment needs attention.

## 8. Scientific visualisation integrity

Every non-literal visual must be classified in the shot brief:
- OBSERVATION — what a person could directly see with the stated setup;
- MEASUREMENT — instrument output or recorded data;
- MODEL — simplified representation, diagram, simulation or analogy;
- RECONSTRUCTION — evidence-based account of something not directly witnessed;
- IMAGINATION — metaphor or character fantasy, clearly signalled as such.

Never present a model as a photograph or a metaphor as a mechanism. Use transitions, framing, labels or character dialogue to signal when the camera enters a model. Do not invent experimental results, scale relationships, colours, structures or causal steps for visual convenience.

For each scientific shot, the research card must identify the claim, evidence/source, confidence/limits, visual classification and reviewer.

## 9. Camera and composition

Camera language must be repeatable and motivated:
- wide shot establishes place and spatial relationships;
- medium shot supports interaction and group dynamics;
- close-up reveals expressions or the key physical effect;
- macro view requires an explicit scale transition;
- point-of-view shot is used only when it clarifies what a character sees.

Keep the subject and critical action inside mobile-safe framing. Avoid rapid camera motion during explanation, unsafe imitation, or confusing spatial continuity. Define shot scale, camera movement, lens/perspective conventions and safe title areas in the style test.

## 10. Motion and timing

Movement communicates intention and evidence. Establish a motion guide for:
- character idle, anticipation, surprise, listening and discovery;
- action timing and readable key poses;
- camera moves and transitions;
- effects timing (bubbles, ripples, light, particles);
- pauses that let a child inspect a result.

Do not add motion merely to satisfy a fixed cut interval. Pacing must follow comprehension and emotional rhythm. Preserve cause-and-effect order: setup → action → observable result → interpretation.

## 11. Typography and graphics

Typography and interface graphics are a separate layer added during edit/compositing, not baked into generated artwork. Use a small, consistent hierarchy for episode title, key word, labels and adult-facing credits. Verify legibility, language coverage and licensing. Never use tiny labels to carry information essential to understanding.

## 12. Asset pipeline and naming

Suggested folders:
- `visual_bible/styleframes/`
- `visual_bible/palettes/`
- `visual_bible/environments/`
- `visual_bible/props/`
- `visual_bible/science_models/`
- `episodes/<episode_id>/boards/`
- `episodes/<episode_id>/layouts/`
- `episodes/<episode_id>/renders/`

Suggested names: `env_workshop_establishing_v001.png`, `styleframe_A_bubble_macro_v001.png`, `science_model_thin_film_v001.png`.

Each asset record must contain stable ID, version, author, source/reference, rights/licence, creation date, approval state, approver, intended use and superseded version. Heavy video masters belong in managed storage, not Git history.

## 13. Shot brief — required fields

Every production shot must specify:
1. episode ID and shot ID;
2. narrative purpose;
3. visible action and subject;
4. shot size, angle and camera movement;
5. character IDs and approved asset versions;
6. environment and prop IDs;
7. lighting and colour-script reference;
8. motion/effects notes and duration estimate;
9. scientific visualisation class, if applicable;
10. dialogue, sound and subtitle cue;
11. safety, accessibility and continuity notes;
12. reviewer and approval state.

## 14. Quality gates

**V0 — Reference audit:** collect existing art, renders, prompts, scripts, brand assets and rights records. Identify contradictions.

**V1 — Style test:** produce three style directions and the five representative shots; compare cost and repeatability.

**V2 — Visual lock:** approve style, colour, lighting, camera, environment families and typography rules.

**V3 — Pilot validation:** create a representative scene from storyboard through animatic and final composite; test mobile readability and science clarity.

**V4 — Production readiness:** all required assets versioned; rights recorded; shot briefs complete; independent artist can reproduce the look.

**V5 — Episode QC:** on-model characters, coherent backgrounds, correct visual classification, readable edit, clean audio and platform-ready masters.

No final animation begins before V2. No episode is considered publish-ready until V5 and all separate scientific, safety, rights and platform checks pass.

## 15. Definition of Done

- [ ] Existing visual assets and rights inventoried.
- [ ] Three style directions created for the same scene.
- [ ] Style scorecard completed and creative decision recorded.
- [ ] Palette, lighting, camera and environment rules approved.
- [ ] Scientific visualisation taxonomy applied to pilot shots.
- [ ] Representative animatic and composite validated.
- [ ] Asset naming/version registry in place.
- [ ] Independent reproduction test passed.
- [ ] Character Bible references resolved and cross-linked.
- [ ] No unresolved high-severity continuity or rights issue.

**Current status:** production specification drafted; visual direction, artwork and style lock remain OPEN. This document does not claim that final styleframes, palettes, environments or finished animation exist.

## 16. Practice references

- Toei Animation, *PERO'S REPORT 2024*, animation workflow: planning, script, storyboard, key animation, colour designation, video, colouring, effects, backgrounds, CG, compositing and recording/editing. https://corp.toei-anim.co.jp/en/ir/library/Report/main/00/teaserItems1/0/linkList/0/link/PEROS%20REPORT%202024_en_open.pdf
- Animwood, *Animated Series Production Guide*: series bible, visual development, styleframes, colourboards, animatics, layouts, animation and compositing. https://animwood.com/blog/animation-production/animated-series-production-guide
- Falmouth University, *Art of Animation* production overview: storyboard, concept art, design bible, animatic, layout, audio and key animation. https://repository.falmouth.ac.uk/4767/23/Art%20of%20Animation%20Exhibition%20Brochure.pdf

These sources inform production workflow; they do not define the GENESIS art direction.
