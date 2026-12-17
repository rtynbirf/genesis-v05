# AAPS-MI-014 — GENESIS Production Artifacts: Cross-Branch Source Recovery

**Date:** 2026-12-17  
**Target:** C14, C17, I74, I75 (and adjacent C13/C16 interfaces)  
**Evidence class:** HISTORICAL repository artifacts; not original AAPS cycle specifications  
**Source ref:** `genesis/production-conveyor-v1`  
**Source branch HEAD at inspection:** `3d09ac8dcfae0ed478eda411dd77c1a7b9e9eb57`  
**Tree:** complete recursive tree, 106 entries, not truncated

## 1. Why this branch matters

The previous AAPS recovery pass focused on AAPS identifiers and the current/default repository tree. A targeted scan of the non-default `genesis/*` branches found a substantial production-artifact family in `genesis/production-conveyor-v1`. The branch contains actual GENESIS production documents, not AAPS C-cycle documents. They provide stronger historical evidence for concrete capabilities and boundaries, and must be treated as candidate source material rather than silently relabelled as C14/C17/I74/I75 specifications.

The inspected branch set included character-bible, wardrobe, playable-animatic, production-package, screenplay, storyboard, production-conveyor and visual-bible branches. Recursive trees inspected for these refs were complete and non-truncated. The production-conveyor branch was selected because it contained the broadest coherent set of relevant artifacts.

## 2. Source inventory and provenance

All paths below are under `GENESIS/production/apo-chemu/` in `rtynbirf/genesis-v05`, ref `genesis/production-conveyor-v1`.

| Artifact | Blob SHA | First located path commit (UTC) | What it establishes |
|---|---|---|---|
| `CHARACTER_BIBLE.md` | `c96018763d046dc88575548b3554a43f21c03773` | `584798d545cce17cc9f1b5631b88e109d2946c16`, 2026-12-16 11:16:07 | Character identity record fields, reference pack, canon authority, review and approval gates |
| `VISUAL_BIBLE.md` | `247685fac03d3f4980ec4ed1bfa472f5fe5ee5ea` | `32472ac6ae9cb8bc66475ccb88e23d72cc8ee65a`, 2026-12-16 11:18:34 | Visual system, style selection, camera/composition, scientific visualisation, motion, assets and shot briefs |
| `CHARACTER_MODEL_SHEETS_SPEC.md` | `6c4375937e9ad5a06c3829f2f311c3b62d249f01` | `97f9ac8fa69953d7d89be12565499de731fa9fd9`, 2026-12-16 11:28:59 | Concrete model-sheet production specification |
| `PILOT_001_STORYBOARD_SHOTLIST.md` | `1a726805b73803d10af5cd33bb1f9006fb96a552` | `efe04cc4f80990143413b4e789230294f354decd`, 2026-12-16 12:00:47 | A pilot-specific shot list and continuity/animatic acceptance criteria |
| `PILOT_001_ANIMATIC_TIMING.md` | `013804b4b7c0f6df9ae1a5c8a6743a2a760317d9` | `f71b5d53f4c97866c68bafcc4419b1983b19ceeb`, 2026-12-16 12:06:04 | Timing proposal and review tests; explicitly not a rendered animatic |
| `PRODUCTION_GATES_G0_G7.md` | `2cd2b13d07aea97f2ddb10e0b4142554688d3c5c` | `f3418211d41070f16661580c5325fe2a8216a3e4`, 2026-12-16 21:00:00 | Sequential production gates, inputs, checklists, outputs and PASS rules |
| `PRODUCTION_PIPELINE.json` | `b636df4e8aa8ab45a5ab6efd71446ea1a567dbf2` | present in inspected branch | Machine-readable per-episode gate states and evidence paths |
| `PRODUCTION_TZ_ADDENDUM_v1_1.md` | `446207f8b2ebac04c48026f6c4aa514fe899010c` | present in inspected branch | Accepted-to-execute production addendum and responsibility mapping |
| `REGISTRY.md` | `2e2548f2a61ef57103fec9be91e50fd4c650b7d7` | present in inspected branch | Append-only decisions and issues register |
| `ROADMAP_v1.1.md` | `6a72ae54c9a9fd7cb0a4e7b0e792308bf6e2f980` | present in inspected branch | Project-level staged roadmap and evidence requirements |

The source branch records that the visual canon is still OPEN / NOT APPROVED. These are production specifications and pilot artifacts, not proof that final art, approved model sheets, a finished animatic or released media exist.

## 3. Cycle-by-cycle relevance and non-equivalence

### C14 — Storyboard & Animatic

**Historical evidence found:**
- `PILOT_001_STORYBOARD_SHOTLIST.md`: ten pilot shots with scene, framing/action, dialogue/audio and editorial purpose; explicit continuity requirements and animatic acceptance tests.
- `PILOT_001_ANIMATIC_TIMING.md`: seven sequence timing ranges and mute/audio-only/pause/mobile/confusion/accessibility review tests. It explicitly says timing is an estimate and no animatic has been rendered.
- `PRODUCTION_GATES_G0_G7.md`: G5 defines animatic input, checklist, output and PASS condition. G5 requires a full temporal run and issue logging.

**What this recovers:** a concrete pilot-level storyboard/animatic workflow, a limited shot-list structure, timing proposal, continuity rules and review tests.

**What it does not recover:** C14's original 16-section specification, 12 canonical operations, 13 output artifacts, general Animatic Package schema, frame-rate/timebase contract, reusable cross-project operations or exact C12/C13 machine interfaces.

**Verdict:** HISTORICAL adjacent production evidence. C14 remains chat-recovered ACCEPTED; its original AAPS contract remains UNKNOWN.

### C17 — Visual Bible

**Historical evidence found:**
- `VISUAL_BIBLE.md` defines a visual system covering characters, environments, props, scientific visualisations, camera, colour, light, motion and delivery.
- It defines authority ordering: approved versioned assets and signed-off decisions outrank the Visual Bible/Character Bible; episode boards and prompts rank below.
- It distinguishes OBSERVATION, MEASUREMENT, MODEL, RECONSTRUCTION and IMAGINATION.
- It defines asset provenance/version fields and required shot-brief fields.
- `CHARACTER_BIBLE.md` states the visual canon is not yet approved and defines approval gates.

**What this recovers:** a concrete human-readable visual production bible and authority/asset rules.

**What it does not recover:** C17's reported machine-readable layer, accepted lifecycle enum, formal asset schema, transition rules, conflict/supersession semantics or AAPS I74/I75 interfaces.

**Verdict:** HISTORICAL Visual Bible artifact. Strong evidence for the human-readable side of the C17 concept, not proof of the C17 machine contract.

### I74 — Character Identity

**Historical evidence found in `CHARACTER_BIBLE.md`:**
- stable character IDs and required identity record fields;
- identity includes silhouette, proportions, colour, materials, costume, signature props, movement, voice, boundaries and prohibited changes;
- approved, versioned reference assets outrank descriptive prose, prompts, recent renders and artist interpretation;
- no appearance/palette/costume/proportion is canon until source references and authorial approval are obtained;
- model sheets, turnarounds, expression/action sheets, colour models, lineup and do/don't sheets are enumerated;
- per-shot on-model checklist and approval gates are defined.

**What it does not recover:** AAPS I74's immutable-feature/criticality/allowed-variation schema, exact multi-component identity acceptance logic, numerical thresholds, cryptographic or machine-verifiable package contract, or the full six-rule interface claimed in chat.

**Verdict:** HISTORICAL adjacent character-identity specification; not the original I74 contract. It also explicitly warns against inferring unapproved character traits.

### I75 — Style Identity

**Historical evidence found:**
- `CHARACTER_BIBLE.md` requires a separate STYLE BIBLE before final animation and enumerates medium/rendering, shape language, line, texture, lighting, materials, camera, colour, backgrounds, typography, captions and graphics.
- `VISUAL_BIBLE.md` defines style exploration and selection gates; style remains OPEN pending representative tests.
- Visual Bible rules prohibit silent override of approved references and distinguish scientific visualisation classes.

**What it does not recover:** I75's verbatim six accepted laws, formal Style Identity Package, style-axis schema, criticality model, allowed/forbidden deviation schema, numerical thresholds or recalibration protocol.

**Verdict:** HISTORICAL adjacent style-governance evidence. Not the original I75 contract.

### C13 and C16

The Visual Bible contains camera/composition guidance and shot-brief requirements relevant to C13; model-sheet, visual production and approval requirements are adjacent to C16. These are not enough to recover either cycle's original contracts, their camera/generation packages, model-provider policy or generation-record schema.

## 4. Production governance cross-check

The source branch contains a sequential G0–G7 pipeline with explicit rules:
- PASS requires existing, non-empty evidence files and completed self-checks;
- PASS cannot skip gates;
- human sign-off is separate from machine PASS;
- nonexistent recordings/renders do not count;
- GENESIS core readiness is separate from series readiness.

The inspected `PRODUCTION_PIPELINE.json` currently records for Pilot 001: G0–G2 PASS, G3–G4 FAIL, G5 BLOCKED, G6–G7 NOT_STARTED. G3 explicitly says model sheets are not approved and visual canon is not approved; G5 says the timing plan exists but animatic video has not been created. These are source-branch declarations, not independently re-run validation results.

This governance model is useful as an existing adjacent mechanism to compare against AAPS production gates. Do not copy its episode-specific gate statuses into AAPS cycle statuses.

## 5. Provenance limitations

- The path-specific commit queries returned one located introduction commit for each of the six primary documents above. This establishes their first located addition in the inspected branch history, not their earliest existence across all repositories or external stores.
- The `genesis/production-conveyor-v1` ref is a non-default branch. Its tree was complete (106 entries, `truncated=false`).
- Other inspected `genesis/*` branch trees were complete as well; several contained subsets of the same production family.
- The branch and documents are not signed proof of AAPS cycle ownership.
- No source file was renamed, moved or copied into the cycle dossiers as if it were the missing original.

## 6. Required follow-up

1. Trace the ancestry of `genesis/production-conveyor-v1` and compare it with `main`, sibling `genesis/*` refs and the AAPS branches.
2. Search other account repositories for the exact document titles and stable package names.
3. Search history for the missing C14 16/12/13 body, C17 machine contract, I74 immutable-feature schema and I75 six-law text.
4. Update C14/C17/I74/I75 dossiers with source-pinned cross-references, preserving the original-contract UNKNOWN status.
5. Only after source reconciliation, consider a formal AAPS↔GENESIS adapter; no adapter is authorized by this assessment.

**Conclusion:** A previously missed non-default GENESIS branch contains real, useful historical production specifications. They materially improve the evidence base for C14, C17, I74 and I75, but do not close any original AAPS contract.
