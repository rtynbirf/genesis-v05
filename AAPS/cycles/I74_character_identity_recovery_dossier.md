# I74 — Character Identity Management: Recovery Dossier

**Evidence status:** CHAT-RECOVERED acceptance + RECONSTRUCTED architectural laws  
**AAPS canonical status:** Original specification not recovered

## Recovered statement
REC-002 records I74 as **Character Identity**, **ACCEPTED / LOCKED**. REC-001 reconstructs I74 as Character Identity Management 1.0, owning immutable Character ID, immutable features, criticality and context-specific allowed variations.

## Recovered architectural laws
- Character ID is immutable.
- Immutable Features are explicitly enumerated and carry criticality levels.
- Allowed Variations are context-specific, not globally permissive.
- Identity acceptance is multi-component; an average score cannot conceal a critical-feature failure.
- LOCKED means the approved identity package is immutable for downstream use; changes require a new version/review path rather than silent mutation.

## Contract recovery
| Element | Evidence | Status |
|---|---|---|
| Name / version | Character Identity Management 1.0 | RECONSTRUCTED |
| Status | ACCEPTED / LOCKED | CHAT-RECOVERED |
| Owner responsibility | Immutable identity and allowed variation rules | RECONSTRUCTED |
| Inputs / outputs | Character Identity Package named downstream | Partial |
| Feature schema / criticality enum | Concepts recovered; exact schema absent | UNKNOWN |
| Validation / acceptance thresholds | Multi-component and critical-failure rule recovered; exact thresholds absent | Partial / UNKNOWN |
| Change / review protocol | New version/review path | RECONSTRUCTED; details UNKNOWN |

## Responsibility boundary
I74 owns visual identity. CI-021 concerns psychology/personality and is not a competing visual identity owner. ACT-020, MO-013, CA-019 and FE-014 remain distinct behavior, motion, rigging and facial-expression concerns.

## Required next evidence
1. Original I74 specification and immutable source identity.
2. Character ID and Immutable Features schema.
3. Criticality levels and context-specific Allowed Variations schema.
4. Exact identity acceptance logic and version/review transitions.

**Verdict:** Preserve ACCEPTED / LOCKED as chat-recovered. The full I74 contract remains UNKNOWN.


## Historical cross-branch evidence (MI-014)
The non-default GENESIS ref `genesis/production-conveyor-v1` contains `CHARACTER_BIBLE.md`, blob `c96018763d046dc88575548b3554a43f21c03773`, first located at commit `584798d545cce17cc9f1b5631b88e109d2946c16` (2026-12-16 11:16:07 UTC). It defines stable character IDs and a broad identity record, approved-reference authority, model/turnaround/expression/action sheets, per-shot on-model review and approval gates. It explicitly forbids inventing canon from prose or prompts until source references and authorial approval exist. The adjacent `CHARACTER_MODEL_SHEETS_SPEC.md` blob `6c4375937e9ad5a06c3829f2f311c3b62d249f01` defines measurable proportions, palette, silhouette, metadata and asset approval gates, while stating that visual canon is not yet approved.

These are HISTORICAL adjacent character-identity production specifications, not the original I74 contract. They do not supply the claimed immutable-feature/criticality/allowed-variation schema or exact acceptance logic. I74 remains CHAT-RECOVERED ACCEPTED / LOCKED; original contract remains UNKNOWN. See [AAPS-MI-014](../research/AAPS-MI-014_genesis_production_artifact_source_recovery_2026-12-17.md).
