# PILOT 01 — CHARACTER MODEL SHEET & ASSET PIPELINE
Version 1.0.0  
Status: production specification; visual canon not yet approved  
Scope: Tim, Mira, Beep, Pixel, Bublik

## 0. Non-negotiable source-of-truth rule

This document defines what must be captured and how assets are approved. It does **not** invent character appearances. Before drawing final sheets, collect the latest approved character references, names, proportions, palettes and model files from the existing project. If no approved reference exists, mark the design **PROPOSED** and submit it for review; never silently turn a new guess into canon.

## 1. Required deliverables per character

Each character receives one master sheet and one machine-readable metadata record.

### Master sheet
- Full-body front, 3/4, profile and back views at consistent scale.
- Neutral pose plus approved action pose.
- Expression row: neutral, joy, curiosity, surprise, concern, concentration.
- Mouth/phoneme row sufficient for the language and planned dialogue.
- Hand/foot/prop callouts where relevant.
- Silhouette test in solid black.
- Palette swatches with exact HEX values and material notes.
- Relative height and proportion measurements using a shared scale.
- Construction guides: eye line, centre line, joints and deformation limits.
- Version, author, source-reference links and approval status.

### Character-specific checks
| Character | Continuity checks |
|---|---|
| Tim | Child proportions remain stable across poses; expressions read clearly at phone size; no adult-like anatomy drift. |
| Mira | Must read as a distinct silhouette from Tim; expressive but not exaggerated beyond the approved style. |
| Beep | Screen/face, body geometry, light emission and movement constraints must be documented; projected graphics are separate VFX layers. |
| Pixel | Species/body proportions, markings, eye placement and tail/ear silhouette remain consistent; silent reaction acting is legible. |
| Bublik | Body silhouette, markings, muzzle/eyes and movement range remain consistent; reaction poses must not distort the base model. |

These are QA prompts, not descriptions of the characters' canonical appearance.

## 2. Shared style lock

Create a project-wide style reference before final model approval:
- line weight hierarchy and outline policy;
- shape language and corner-rounding rules;
- material response for skin/fur/metal/glass;
- shadow model and light direction;
- colour-management profile and palette naming;
- perspective/camera conventions;
- background detail ceiling;
- texture/noise policy;
- acceptable squash-and-stretch limits.

Do not choose these values independently on each sheet. Derive them from the approved visual bible or submit a single proposed style update.

## 3. File and naming convention

Suggested source layout (adapt to the repository's existing asset architecture after checking it):
```
GENESIS/production/apo-chemu/
  characters/
    tim/
      tim_model_sheet_v001.png
      tim_turnaround_v001.png
      tim_expressions_v001.png
      tim_metadata.json
    mira/
    beep/
    pixel/
    bublik/
  CHARACTER_MODEL_SHEETS_SPEC.md
```

Naming: `<character>_<deliverable>_vNNN.<ext>`. Never overwrite an approved version. Keep editable source files in the team's asset storage; Git should contain lightweight previews, metadata and source links unless the repository explicitly stores art sources.

Metadata minimum:
```json
{
  "character_id": "tim",
  "display_name": "Tim",
  "version": "0.1.0",
  "status": "proposed",
  "source_reference": [],
  "palette": [],
  "proportion_scale": null,
  "approved_by": [],
  "approval_date": null
}
```

## 4. Review gates

**Gate A — reference audit**
- Locate all existing character art and source files.
- Record which version is canonical and who approved it.
- Resolve conflicting references before new drawing begins.

**Gate B — design consistency**
- Five silhouettes are distinguishable.
- Turnarounds match in shape, scale and costume/markings.
- Expressions preserve identity.
- Palette values are recorded, not sampled by eye from screenshots.
- Props and accessories have attachment points.

**Gate C — animation readiness**
- Rig/deformation zones are indicated.
- Mouth shapes cover the actual screenplay phonemes.
- Eyes and brows (if present) have documented ranges.
- No impossible overlaps in the key poses.
- Character remains recognisable at 25%, 50% and 100% viewing scale.

**Gate D — episode integration**
- Test models in the storyboard's wide, medium and close shots.
- Verify lighting and contrast against the episode backgrounds.
- Check that Beep's projected overlays do not obscure dialogue/action.
- Verify Pixel and Bublik's silent reaction beats read without extra dialogue.

**Gate E — approval**
- Every sheet has a version and named approver.
- Unapproved designs remain visibly labelled PROPOSED.
- Approved source and preview are linked from the asset manifest.

## 5. Pilot shot test — minimum set

Before producing all 16 storyboard images, render only these three low-cost tests:
1. Scene 2 group medium shot: Tim, Mira, Beep, Pixel and Bublik together; proves relative scale and group readability.
2. Scene 3 experiment close-up: hands/wand/film plus adult-supervision staging; proves prop and character continuity.
3. Scene 6 split composition: bubble and Earth graphic; proves that the two scientific mechanisms remain visually distinct.

Review these tests before expanding to the full storyboard. This catches expensive style and scale errors early.

## 6. Asset manifest

For each asset record:
- asset ID and filename;
- character ID;
- version and status (proposed / review / approved / retired);
- source file URI or managed-storage reference;
- creator and approver;
- licence/ownership status;
- checksum for final approved exports;
- dependencies (rig, texture, font, brush, plugin);
- last validation date.

## 7. Definition of Done

A character is animation-ready only when:
- [ ] canonical source references are identified;
- [ ] turnaround and expression sheet are complete;
- [ ] palette and proportions are measured;
- [ ] style consistency gate passes;
- [ ] animation-readiness gate passes;
- [ ] three pilot shot tests pass;
- [ ] approval and provenance are recorded.

**Current honest status:** this specification is ready for production use. Character artwork, approved model sheets, rigs and animatic have not been created by this change.
