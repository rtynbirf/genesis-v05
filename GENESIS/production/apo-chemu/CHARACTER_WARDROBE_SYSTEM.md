# GENESIS — CHARACTER WARDROBE SYSTEM
## Costume design, outfit libraries and episode continuity

Version: 1.0.0  
Status: proposed production standard; integrate with the approved character and visual bibles  
Scope: Tim, Mira, Beep, Pixel, Bublik  
Applies to: every episode, short, poster, thumbnail, promotional still and interactive asset

## 1. Core principle

**Identity stays recognisable; clothing is allowed to change.**

A character is not defined by wearing one outfit forever. The series must give every character a coherent personal wardrobe that responds to weather, location, activity, occasion, time, culture of the fictional world and character development.

The wardrobe is not random variation. Every outfit is a designed, named and reusable asset. Changes are intentional, recorded and visually consistent with the character's identity.

Separate:
- **Identity anchors:** face, body proportions, silhouette, hair/fur/markings, characteristic features, voice and personality.
- **Wardrobe anchors:** recurring style preferences, palette relationships, favourite motifs and signature accessories. These can recur without being mandatory in every outfit.
- **Outfit variants:** complete looks selected for a scene or story situation.
- **Temporary state:** coat removed, sleeves rolled, clothes wet/dirty, costume damaged, borrowed item, disguise or other plot-specific change.

Do not mistake wardrobe continuity for outfit immobility.

## 2. Wardrobe architecture per character

Build a wardrobe library for each character, scaled to their role and the stories actually produced. Start with a useful capsule; expand when scripts require it.

| Wardrobe category | Purpose | Typical story triggers |
|---|---|---|
| Everyday / signature casual | Recognisable default, not compulsory uniform | Home, studio, ordinary play |
| Practical / experiment | Comfortable, safe clothing for hands-on inquiry | Workshop, garden, science activity |
| Outdoor / weather | Adapt to rain, cold, heat, wind and season | Park, travel, winter, summer |
| Special occasion | Celebrate character and world | Festival, birthday, performance, ceremony |
| Sport / movement | Support physical action | Games, running, cycling, sports |
| Rest / home | Relaxed private setting | Morning, evening, sleepover |
| Story-specific / cultural | Belong to a particular world or event | Historical visit, local tradition, role-play |
| Costume / pretend-play | Imaginative role without changing identity | Explorer, astronaut, theatre, make-believe |

Not every character needs every category immediately. Never add a category merely to fill a quota. For each principal character, approve at least three distinct complete looks before declaring the wardrobe system operational: everyday, activity-specific and weather/occasion variant.

## 3. Individual character wardrobe direction

These are design briefs, not invented canon. Exact cuts, colours, motifs and existing signature items must be derived from approved references and the visual bible. Where no canon exists, present proposals for review rather than silently locking them.

### Tim
- Build a practical everyday capsule with recognisable shape language.
- Add an experiment outfit that permits safe movement and can include a story-appropriate protective layer or apron.
- Add outdoor/weather layers and at least one special-occasion look.
- Clothes should support his curiosity and physical acting; avoid details that obscure hands or facial performance in close-ups.

### Mira
- Give her a wardrobe with its own coherent preferences, distinct from Tim's without relying on stereotypes.
- Include everyday, practical inquiry, weather and special-occasion variants.
- Her clothing should support confident movement, demonstrations and expressive gestures.
- Preserve her established silhouette and approved identity anchors across all looks.

### Beep
- Decide whether Beep literally wears garments, swaps modular shells, uses detachable accessories, or changes interface skins. Follow the established world logic.
- Define functional variants: everyday mode, outdoor/weather protection if needed, workshop/safety mode, celebration mode.
- Changes must preserve recognisable body geometry, face/display placement, lights and movement constraints.
- Record whether an accessory is physical, projected UI or a temporary graphic overlay.

### Pixel
- Do not force human clothing onto an animal character by default.
- Use natural appearance as the base; optional collar, harness, seasonal accessory or story costume only where safe, comfortable in-world and consistent with approved design.
- Keep markings, fur/feather pattern, proportions and movement unobstructed.
- Never depict restrictive or hazardous accessories as normal.

### Bublik
- As with Pixel, begin from the approved animal design and natural appearance.
- Accessories or playful costume pieces are optional story choices, not a permanent uniform.
- Record fit, scale, attachment and movement; never obscure eyes, muzzle, ears or other expressive features.

## 4. Outfit asset specification

Every outfit receives a unique stable ID, for example:
- TIM_WARD_EVERYDAY_01
- TIM_WARD_EXPERIMENT_01
- MIRA_WARD_OUTDOOR_RAIN_01
- BEEP_MODE_WORKSHOP_01

The ID is an example convention; adopt repository naming conventions if they already exist.

Each outfit record must contain:
1. outfit ID and character ID;
2. descriptive name and narrative purpose;
3. canonical front, 3/4, profile and back reference views;
4. garment list in layers, including cut, fit, length, fabric/material and closures;
5. exact palette values and material behaviour;
6. footwear and accessories;
7. hair/fur grooming state if deliberately changed;
8. approved use contexts and prohibited contexts;
9. animation notes: cloth movement, clipping risks, secondary motion;
10. source, version, rights/provenance and approval status.

A costume description must be reproducible. “Blue jacket” is insufficient; specify the garment's identifiable construction and the approved colour reference.

## 5. Script-to-wardrobe breakdown

Before storyboard or image generation, the script supervisor or designated production agent creates a wardrobe breakdown.

For every scene and shot record:
- story day/time and location;
- weather/season where relevant;
- activity and safety needs;
- outfit ID for every visible character;
- accessories and carried props;
- entry state and exit state;
- any change on camera or between shots;
- narrative reason for the change.

Example for Pilot 001 (provisional until the character canon and scene design are approved):

| Scene | Context | Wardrobe direction |
|---|---|---|
| 1 | Bubble opening / garden | Use the episode's selected outdoor look; check continuity into scene 2 if same story moment |
| 2 | Garden workshop | Everyday or outdoor look, selected once and held consistently |
| 3 | Adult-supervised experiment | Practical experiment look; optional protective apron only if approved and useful |
| 4 | Bubble release | Same experiment look as scene 3; no unexplained outfit swap |
| 5 | Explanation graphic | Same look; graphics must not imply a costume change |
| 6 | Earth comparison | Same look unless story time/location changes |
| 7 | Observation invitation | Practical look retained; any cleanup/change shown or recorded |
| 8 | Next-question hook | Same continuous scene look; new outfit only if the story deliberately jumps in time |

Pilot 001 is one continuous garden sequence. **Do not change outfits between its scenes just to showcase the wardrobe.** Demonstrate the wardrobe library across episodes and genuine story contexts, not arbitrary mid-scene changes.

## 6. Change logic and continuity

A change is valid when motivated by one or more of:
- time passing (morning/evening, another day);
- weather or environment;
- activity, comfort or safety;
- occasion or cultural context;
- role-play or disguise that the story acknowledges;
- character growth or a meaningful story event.

For every change, record:
- last shot in previous outfit;
- first shot in new outfit;
- whether the change is shown, implied by a time cut, or happens off-screen;
- whether accessories/props move with the character;
- whether the new state carries into later scenes/episodes.

Never allow an image model or artist to invent a new outfit accidentally. Equally, never reject a scripted and approved change as a continuity error.

## 7. Wardrobe continuity ledger

Maintain a machine-readable ledger keyed by episode, scene and shot. Suggested fields:

```json
{
  "episode_id": "EPISODE_001",
  "scene_id": "S03",
  "shot_id": "S03_SH02",
  "character_id": "tim",
  "outfit_id": "TIM_WARD_EXPERIMENT_01",
  "outfit_version": "0.1.0",
  "accessories": [],
  "state_in": "clean, dry, sleeves as approved",
  "state_out": "unchanged",
  "change_reason": null,
  "reference_assets": [],
  "approval_status": "proposed"
}
```

This is an illustrative schema, not a claim that the example outfit already exists.

## 8. Production and review workflow

**Gate 1 — Canon audit:** inspect existing character bible, approved art, visual bible and earlier episode frames. Record fixed identity anchors and existing wardrobe facts.

**Gate 2 — Wardrobe concepts:** create contact sheets for each character's capsule. Compare silhouettes and palette relationships as a group. Obtain design approval before detailed turnarounds.

**Gate 3 — Outfit turnarounds:** front, 3/4, profile, back, fabric/material callouts, accessory close-ups and action poses for each approved outfit.

**Gate 4 — Animation test:** check cloth/accessory movement, deformations, intersections, rig compatibility and readability at wide/medium/close shot scales.

**Gate 5 — Script breakdown:** assign outfit IDs to scenes and shots; log all changes and state transitions.

**Gate 6 — Continuity QA:** compare adjacent shots and the episode contact sheet against the ledger. Repair accidental drift; preserve intentional approved variation.

**Gate 7 — Release archive:** retain source files, previews, approvals, versions and provenance. Never overwrite the original outfit when a variant is created.

## 9. Design and story quality rules

- A wardrobe communicates personality and context but must not reduce a character to a stereotype.
- Different characters should have distinct tastes, not merely different colours.
- Repetition is useful: favourite garments can recur and become familiar, but are not mandatory every day.
- A practical outfit must be practical in the action shown.
- Do not use clothing as a substitute for character development.
- Do not introduce expensive outfit complexity that has no story, visual or merchandising value.
- Make outfit changes legible to children through context, not exposition.
- Keep a small, reusable capsule before expanding to dozens of looks.
- Clothing should not distract from the scientific idea or obscure key actions.
- For animals and robots, wardrobe logic must respect anatomy and world rules.

## 10. Definition of Done

The wardrobe system is operational when:
- [ ] each principal character has a canon audit;
- [ ] each has at least three approved, distinct looks or documented reasons for a smaller set;
- [ ] every look has an ID, turnaround and metadata;
- [ ] the visual bible defines identity anchors separately from variable wardrobe;
- [ ] Pilot 001 scene/shot breakdown is complete and coherent;
- [ ] no arbitrary costume changes occur inside continuous action;
- [ ] animation and safety checks pass;
- [ ] a continuity ledger and change log are maintained;
- [ ] all artwork rights and approvals are recorded.

**Honest status:** this document establishes the wardrobe system and pilot breakdown. It does not claim that outfit artwork, model sheets or rigs have already been created or approved.
