# AAPS-MI-014 — GENESIS Artifact-to-Cycle Reconciliation & Conflict Audit

**Date:** 2026-12-18  
**Status:** SOURCE-VERIFIED CANDIDATE MAPPING / TWO OPEN HIGH-SEVERITY CONFLICTS  
**Machine-readable result:** `AAPS/architecture/genesis_ep001_cycle_artifact_reconciliation.v0.1.0.json`

## Result

Inspected the live `GENESIS/production/apo-chemu/` artifacts and mapped 13 concrete production artifacts to candidate AAPS domains. This is a source-to-domain mapping, not a recovered canonical MCR or approval of cycle contracts.

### Candidate mapping

| Existing GENESIS artifact | Candidate AAPS owner | Evidence |
|---|---|---|
| `episodes/apo-chemu-001.json` | NAR-022 | Story facts, science claims, qualifiers and boundaries |
| `EPISODE_001_SCREENPLAY_v2.md` | NAR-022 | Causal scene sequence, dramatic function and information revelation |
| `PILOT_001_STORYBOARD_SHOTLIST.md` | C14 | 35-shot breakdown, camera, action, dialogue, SFX and wardrobe |
| `PILOT_001_ANIMATIC_TIMING.md` | C14 | Scene timing, action beats and transitions |
| `PILOT_001_ANIMATIC_REPORT.md` | C14 / GENESIS G5 | Animatic run evidence and recorded findings |
| `CHARACTER_BIBLE.md` | I74 | Character identity anchors and continuity rules |
| `CHARACTER_MODEL_SHEETS_SPEC.md` | I74 | Identity reference-sheet requirements |
| `VISUAL_BIBLE.md`, `VISUAL_CANON_v1.md` | I75 | Visual style system and approved style decision |
| `PILOT_001_AUDIO_CUE_SHEET.md` | AU-015 | Voice, music, SFX, balance and licensing inputs |
| `agent_visual_qc.md`, `agent_sound_qc.md` | GENESIS G6 | Existing independent source-owned QC evidence |
| `PILOT_001_RELEASE_MANIFEST.json` | PROD-024 | Artifact lineage and release-state input |

Every candidate mapping is explicitly marked `CANDIDATE_NOT_CANONICAL`. AAPS consumes these artifacts read-only; GENESIS retains artifact and verdict authority.

## Important distinction for NAR-022

The live source already separates different information layers, although it does not yet expose a canonical AAPS object contract:
- episode claims JSON records story-world facts, scientific claims, qualifiers and boundaries;
- screenplay records causal scene progression, dramatic function and editorial locks;
- shotlist and animatic timing record the audience-facing order, framing, beats and transitions.

This supports the NAR-022 distinction between Story, Plot and Narrative as a mapping hypothesis. It does not prove that GENESIS already implements a complete narrative engine.

## Findings requiring reconciliation

### CONFLICT-001 — Model-sheet status (HIGH)

Three live documents disagree:
- `CHARACTER_BIBLE.md` says five v1 model sheets are CANON under decision РШ-018.
- `assets/model-sheets/MODEL_SHEETS_INDEX.md` says all five are PROPOSED pending owner approval.
- `CHARACTER_MODEL_SHEETS_SPEC.md` also describes generated sheets as PROPOSED pending owner approval.

AAPS does not choose which GENESIS document wins. The source owner must reconcile the index/spec against РШ-018 and the Character Bible. Until then, AAPS preserves the conflict and does not promote or demote any asset.

### CONFLICT-002 — Two visual production lines (HIGH)

`PRODUCTION_GATES_G0_G7.md` requires approved visual concept and model sheets at G3. `DECISIONS_LOG.md` records РШ-018 for line A, while РШ-021 explicitly preserves a separate line B visual canon and defers the unified choice to the owner.

Therefore no global visual canon can be inferred from the presence of either line. Track provenance and authority per line.

### CONFLICT-003 — G6 build versus acceptance (MEDIUM; semantically consistent)

The release manifest says `g6_built_pending_human_acceptance`; the G6 acceptance report says BLOCKED pending owner, sound, safety and platform review. These are consistent when technical build completion is kept separate from release acceptance. Do not convert a technical QC PASS into human signoff.

## Source fingerprints

The JSON map records Git blob SHAs for all 13 mapped artifacts and the conflicting source documents. It is designed for later drift detection and field-level reconciliation.

## Guardrails

- GENESIS G0–G7 are production gates, not AAPS cycle IDs.
- Candidate mappings do not recover canonical C12–C17 / I74–I75 contracts.
- Source-system verdicts and signoffs remain authoritative.
- No GENESIS production file, asset, gate status or release manifest was modified.
- No new QA engine, narrative engine, world-state engine or generic orchestration engine is proposed.

## Next engineering action

Reconcile the two high-severity visual-authority conflicts at the GENESIS source, then extend the same fingerprinted artifact mapping to EP002/EP003 and the existing model/asset inventories. Only after that should canonical cycle input/output contracts be approved.
