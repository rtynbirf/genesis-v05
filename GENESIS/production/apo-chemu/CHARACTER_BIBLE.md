# GENESIS × «А ПОЧЕМУ?» — CHARACTER BIBLE

Version: 1.0.0  
Status: production specification draft — visual canon NOT YET APPROVED  
Owner: GENESIS editorial / art direction  
Scope: recurring cast across episodes, shorts, thumbnails, learning materials and platform adaptations.

## 1. Purpose and authority

This document establishes the production rules needed to keep recurring characters recognizable across artists, tools, episodes and platforms. It is the written companion to the approved visual model sheets. It does not invent or replace existing character designs.

**Canon rule:** an approved, versioned reference asset outranks descriptive prose, prompts, recent renders and individual artist interpretation. Until the original character references are collected and approved, no new appearance, palette, costume, body proportions, species details or signature props may be declared canonical.

## 2. Known cast register

The production materials currently name five recurring characters. The names below are confirmed; detailed traits remain unverified and are intentionally marked OPEN.

| Character ID | Name | Confirmed information | Still to approve |
|---|---|---|---|
| tim | Тим | Named cast member; dialogue role in pilot scripts | Appearance, age presentation, silhouette, personality, voice, movement |
| mira | Мира | Named cast member; often voices observations and explanatory questions in pilot 002 | Appearance, age presentation, silhouette, personality, voice, movement |
| beep | Бип | Named cast member; comic lines in pilot 002 | Form/species, scale, silhouette, personality, voice, movement |
| pixel | Пиксель | Identified as a cat in pilot 002 | Coat pattern, proportions, personality, vocalisation, movement |
| bublik | Бублик | Identified as a puppy in pilot 002 | Breed/type not specified; coat, proportions, personality, vocalisation, movement |

Do not infer that the dialogue distribution above is a permanent character hierarchy. Scripts may evolve after editorial review.

## 3. Character identity record — required fields

Create one record per character and complete it only from approved references and authorial decisions:

- canonical name, stable ID, pronunciation;
- story function and relationship map;
- age presentation (if applicable; never infer a real age);
- core motivation, strengths, limitations, fears and boundaries;
- how the character asks questions, responds to uncertainty and treats mistakes;
- speech rhythm, vocabulary range, voice direction and approved voice asset;
- silhouette description and recognisable features;
- body/head proportions with a measurable guide;
- exact colour swatches (HEX/RGB/print values as relevant);
- materials, costume and approved variants;
- signature props and which side/hand they occupy;
- movement vocabulary, posture, idle animation and gesture habits;
- accessibility and representation notes;
- prohibited changes and known failure modes.

## 4. Visual reference pack — minimum handoff

For each principal character, art direction must approve:

1. Model sheet: construction shapes, proportion grid and identifying features.
2. Turnaround: front, 3/4 front, profile, 3/4 back and back; use additional views where the design requires them.
3. Expression sheet: neutral, joy, curiosity, surprise, confusion, sadness, fear, frustration, concentration and reassurance. Emotions must remain readable and age-appropriate.
4. Action/pose sheet: listening, noticing, asking, testing, explaining, celebrating a discovery, admitting uncertainty and cooperating.
5. Colour model: named flat-colour swatches and material notes.
6. Mouth/phoneme sheet when dialogue animation requires lip sync.
7. Cast lineup on a shared ground line with relative scale.
8. Prop and costume sheets for recurring or transformation-critical items.
9. Do/don't sheet showing frequent drift and prohibited redesigns.

A single attractive portrait is not an animation handoff. Sheets must work for production at the intended screen size and animation method.

## 5. Series-wide style lock

Art direction must approve a separate STYLE BIBLE before final animation. It must define:

- medium and rendering approach (2D, 3D, hybrid, stop-motion look, etc.);
- shape language, line weight, texture and detail density;
- lighting, shadow, materials and environment treatment;
- camera language, framing and depth;
- colour script and contrast rules;
- background-to-character separation;
- title cards, typography, captions and graphic overlays;
- rules for diagrams and scientific visualisations.

Scientific diagrams must be visually distinguishable from literal scenes. Label models as models when a child could mistake a schematic for a photograph or a molecular-scale depiction.

## 6. Performance and educational integrity

- Characters model curiosity, not omniscience.
- A character may propose an incorrect hypothesis without being mocked or labelled foolish.
- No character should shame a child for not knowing, asking, changing their mind or making a mistake.
- Explanations should emerge from observations, tests and evidence; characters must not pretend an unperformed experiment was conducted.
- Humour must not depend on humiliation, stereotypes, disability, body features, accent or fear.
- Characters may disagree respectfully and revise their views when evidence changes.
- Do not give one character a permanent monopoly on intelligence or agency; distribute meaningful discovery and initiative across the cast.
- Do not portray unsafe imitation as a joke or reward.

## 7. Voice and sound identity

Before recording or synthesis, approve a voice card for each speaking character: vocal range, timbre, pace, articulation, emotional range, pronunciation, language variants and sample lines. Secure rights and consent for all human voice performances and any synthetic voice inputs/outputs. Do not clone a voice without documented authorisation.

Sound motifs may support recognition but must not replace dialogue clarity. Music and effects require a rights record.

## 8. Naming, files and version control

Use stable IDs, not translated display names, in production data.

Suggested asset names:
- `char_tim_model_v001.png`
- `char_tim_turnaround_v001.png`
- `char_tim_expression_v001.png`
- `char_tim_palette_v001.json`
- `char_cast_lineup_v001.png`
- `style_genesis_v001.md`

Every approved asset record must include: asset ID, filename/path, version, creator, creation date, rights/licence, approver, approval date, source/reference links and supersedes (if applicable).

Never overwrite an approved reference silently. Increment the version and record why the change was made and which episodes/assets require review.

## 9. On-model review checklist

A shot passes only when:
- silhouette and proportions match the approved model;
- face, markings, costume and signature details are on-model;
- palette and materials match the colour model;
- scale and spatial relationships match the lineup;
- expression and pose are within the approved performance range;
- voice and speech behaviour match the voice card;
- no unapproved accessory, costume or anatomy has appeared;
- style matches the series-wide style lock;
- scientific visualisations are not misleading;
- source assets and rights are traceable.

Review at thumbnail size as well as full resolution. A character should remain recognisable in silhouette and in a small mobile frame.

## 10. Approval gates

| Gate | Required output | Exit condition |
|---|---|---|
| G0 — Reference collection | Existing drawings, prompts, scripts, voice notes, rights records | All source material inventoried; conflicts listed |
| G1 — Character definition | Completed identity records | Editorial and art direction approve traits |
| G2 — Visual canon | Model sheets, turnarounds, expressions, lineup, colour models | All principal cast approved and versioned |
| G3 — Style canon | Style Bible and sample scene | Series look approved across a test scene |
| G4 — Animation handoff | Pose, mouth, prop and rig/animation notes | Independent artist can reproduce characters |
| G5 — Pilot validation | One short scene with full cast | On-model review passes; issues logged and resolved |

No episode enters final animation before G2 and G3. No public release before the applicable scientific, safety, rights and technical gates also pass.

## 11. Open decisions — do not silently guess

1. Obtain the original character designs and any previous reference images from the project repository/team.
2. Confirm whether all five named characters appear in every episode or whether the cast rotates.
3. Confirm intended age range and language variants.
4. Confirm animation medium and production toolchain.
5. Confirm ownership and licensing of existing designs, voices, music and generated assets.
6. Approve character personalities and dialogue boundaries with the creative owner.
7. Decide whether Pixel and Bublik speak, vocalise only or communicate non-verbally.

## 12. Sources and practice basis

The production structure follows established animation handoff practices: model sheets, turnarounds, expression sheets, lineup/scale references, action poses and mouth charts. These materials help different artists maintain consistent designs.

- Toon Boom Help Centre, “Character Design 03: Finalizing the character sheets”: https://helpcentre.toonboom.com/hc/en-ca/articles/57134612631955-Character-Design-03-Finalizing-the-character-sheets
- Animation World Network, “Animation Layout: Layout Support Material”: https://www.awn.com/animationworld/animation-layout-layout-support-material
- CBSE Animator curriculum, character design/model sheets and expression sheets: https://cbseacademic.nic.in/web_material/Curriculum25/publication/srsec/821_Animator_XII.pdf

These sources inform the production format; they do not define GENESIS character canon.

## 13. Definition of Done

- [ ] Existing character references inventoried.
- [ ] All five identity records completed from approved decisions.
- [ ] Turnaround/model/expression/action sheets approved.
- [ ] Cast lineup and palette records approved.
- [ ] Style Bible approved.
- [ ] Voice and rights records complete.
- [ ] One test scene passes independent on-model review.
- [ ] Asset registry and version history updated.
- [ ] No unresolved high-severity continuity issue.

**Current status:** specification drafted; visual canon remains OPEN. This document is not evidence that model sheets, voices or final designs already exist.
