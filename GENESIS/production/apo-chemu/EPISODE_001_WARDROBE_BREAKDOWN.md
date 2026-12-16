# EPISODE 001 — WARDROBE BREAKDOWN
Version: 1.0.0  
Status: provisional production breakdown; outfit IDs are placeholders pending canon audit  
Related standards: CHARACTER_MODEL_SHEETS_SPEC.md, CHARACTER_WARDROBE_SYSTEM.md

## Continuity assumption

The eight scenes in Pilot 001 describe one continuous garden experiment unless the locked screenplay explicitly marks a time jump. Therefore each character retains the same outfit throughout the sequence. Changes in pose, camera angle, lighting or explanatory graphics are not costume changes.

No final garment colours, cuts or character appearances are invented here. The approved character bible and visual references take precedence.

## Scene-by-scene ledger

| Scene | Story beat | Tim | Mira | Beep | Pixel | Bublik | Continuity note |
|---|---|---|---|---|---|---|---|
| S01 | Opening / garden | TIM_WARD_OUTDOOR_PENDING | MIRA_WARD_OUTDOOR_PENDING | BEEP_MODE_DEFAULT_PENDING | PIXEL_NATURAL_PENDING | BUBLIK_NATURAL_PENDING | Establish starting look; confirm against canon. |
| S02 | Group introduction | same as S01 | same as S01 | same as S01 | same as S01 | same as S01 | Match S01 exactly. |
| S03 | Supervised experiment | TIM_WARD_EXPERIMENT_PENDING* | MIRA_WARD_EXPERIMENT_PENDING* | BEEP_MODE_WORKSHOP_PENDING* | same as S01 | same as S01 | Only use a distinct experiment look if a visible change is scripted; otherwise retain S01. |
| S04 | Bubble release | match S03 | match S03 | match S03 | match S01 | match S01 | No unexplained change during continuous action. |
| S05 | Explain observation | match S03 | match S03 | match S03 | match S01 | match S01 | Graphics are overlays, not wardrobe. |
| S06 | Earth comparison | match S03 | match S03 | match S03 | match S01 | match S01 | Maintain all costume and accessory states. |
| S07 | Child's observation | match S03 | match S03 | match S03 | match S01 | match S01 | Record any wet/dirty state only if visibly caused. |
| S08 | Next-question hook | match S03 | match S03 | match S03 | match S01 | match S01 | End in the same story-state as S07. |

*The experiment outfit is conditional. If S03 is not a new moment requiring protective clothing, keep the S01 look. Do not stage a gratuitous costume change. Safety equipment must be justified by the actual activity and adult-supervision design.

## Shot-level state fields

Before boards are locked, add one row per shot with:
- outfit ID and approved version;
- accessories and carried props;
- garment state (clean/wet/dirty/damaged; sleeves/hood/zipper);
- entry and exit state;
- change reason and transition shot, if any;
- exact reference asset for image/video generation.

## Open production decisions

1. Confirm the canonical character designs and existing clothing references.
2. Confirm whether the experiment requires any protective garment based on the final action and safety review.
3. Confirm whether Beep changes a physical shell, attaches an accessory, or only changes projected interface graphics.
4. Confirm Pixel and Bublik's species/anatomy-specific accessory policy from approved designs.
5. Replace all PENDING IDs with approved wardrobe asset IDs before final image generation.

## Release gate

This breakdown is not image-generation-ready until all five characters' source references are linked and every placeholder ID is resolved. A placeholder is never a prompt to invent a costume.
