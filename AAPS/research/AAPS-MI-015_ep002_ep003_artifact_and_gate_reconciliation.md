# AAPS-MI-015 — EP002 / EP003 Artifact and Gate Reconciliation

**Date:** 2026-12-18  
**Result:** 12 source artifacts fingerprinted; read-only map committed.  
**Machine map:** `AAPS/architecture/genesis_ep002_ep003_cycle_artifact_reconciliation.v0.1.0.json`

## Work performed

Inspected the live EP002 and EP003 episode records, screenplays, storyboards, science cards, safety cards, wardrobe breakdown and EP002 release manifest. Recorded exact Git blob SHAs and candidate AAPS domain mappings.

| Episode | Existing source | Candidate AAPS domain | What it actually contains |
|---|---|---|---|
| EP002 | episode claims JSON + screenplay | NAR-022 | episode facts, science boundaries, scene causality, editorial lock |
| EP002 | storyboard | C14 | camera/shot breakdown, scene timing and animation constraints |
| EP002 | science card | SCIENCE/G0 | claims, source notes, qualifiers; final editor sign-off still required |
| EP002 | safety card | SAFE/G1 | adult-operated experiments and mitigations; child-safety specialist sign-off still required |
| EP002 | release manifest | PROD-024 | production draft and asset lineage, not release acceptance |
| EP003 | episode claims JSON + screenplay | NAR-022 | learning goal, story order and science claims |
| EP003 | storyboard | C14 | G3 shot breakdown, vertical safe area and model-layer rules |
| EP003 | science card | SCIENCE/G0 | scattering claims; ZAM-007 remains OPEN |
| EP003 | safety card | SAFE/G1 | prism and sunset observation constraints |
| EP003 | wardrobe breakdown | I74 | wardrobe continuity and temporary character states |

All mappings are explicitly `CANDIDATE_NOT_CANONICAL`. These domain labels do not claim that original AAPS cycle contracts have been recovered.

## Actionable findings

1. **EP002 is not accepted for production.** Its screenplay explicitly says science/safety/directorial acceptance is pending. G0/G1 evidence cards do not replace expert sign-off.
2. **EP003 remains a draft.** The science card requires final editor sign-off and ZAM-007 (why the sky appears blue rather than violet) is still OPEN.
3. **EP003 visual status is asset-scoped.** Storyboard and wardrobe breakdown say model sheets are PROPOSED / no visual references; Tim and Mira metadata say approved under VISUAL_CANON_v1. Do not infer approval for every character or every sheet.
4. **Continuity is explicit.** EP002's closing hook seeds EP003; EP003's screenplay confirms the handoff. Preserve this dependency rather than duplicating continuity logic.

## Source authority / safety

- GENESIS remains owner of all production artifacts and gate verdicts.
- AAPS mapping is read-only and carries source blob fingerprints.
- G0/G1/G3 are GENESIS gates, not AAPS cycle IDs.
- Pipeline PASS is not human approval.
- No GENESIS source files, manifests, assets or gate states were changed.

## Next implementation target

Build a drift checker over the fingerprinted maps (MI-014 and MI-015): compare current source blob SHAs with recorded SHAs, emit per-artifact `UNCHANGED` / `CHANGED` / `MISSING`, and fail closed on changed source until the mapping is reviewed. This gives AAPS a concrete, non-destructive integration control before further cycle-contract reconstruction.
