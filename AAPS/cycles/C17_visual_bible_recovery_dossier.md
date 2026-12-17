# C17 — Visual Bible: Recovery Dossier

**Evidence status:** CHAT-RECOVERED acceptance + RECONSTRUCTED responsibility summary  
**AAPS canonical status:** Original specification not recovered; machine contract reported DRAFT

## Recovered statement
REC-002 records C17 as **Visual Bible**, **ACCEPTED**. REC-001 describes C17 as a single source of visual truth, assembled in human-readable and machine-readable layers. It aggregates and versions approved visual truth and preserves exact source versions and provenance without overriding upstream identity/style rules.

The retained history separately reports that a C17 machine contract exists in DRAFT; this does not establish a complete or accepted schema.

## Supported boundaries
- C17 is a visual-truth aggregation/versioning layer, not an authority to mutate I74 Character Identity or I75 Style Identity.
- C16 performs visual generation and identity/style checks.
- C17 asset statuses are reported as Reference, Candidate, Approved, Deprecated and Rejected; exact enum spelling/casing must be reconciled against the original schema.
- Source versions and provenance must be preserved.

## Contract recovery
| Element | Evidence | Status |
|---|---|---|
| Name | Visual Bible | CHAT-RECOVERED |
| Status | ACCEPTED | CHAT-RECOVERED |
| Purpose | Single source of visual truth, human + machine layers | RECONSTRUCTED |
| Inputs / outputs | Approved visual truth and versioned assets named | Partial |
| Machine contract | Reported DRAFT | CHAT-RECOVERED; not verified |
| Lifecycle enum | Five statuses reported | Partial |
| Validation / acceptance | Not recovered | UNKNOWN |
| Exact I74/I75 interface | Boundary stated, schema absent | UNKNOWN |

## Non-equivalence and limits
C17 must not be treated as a replacement for I74/I75, nor as permission to alter their locked packages. The full machine contract, asset schema, versioning/supersession semantics, conflict rules and acceptance thresholds remain unknown.

## Required next evidence
1. Original C17 specification and draft machine contract.
2. Human-readable and machine-readable layer definitions.
3. Exact asset lifecycle enum and transition rules.
4. Provenance, supersession and conflict-resolution rules.
5. Exact interface with C16, I74 and I75.

**Verdict:** Preserve ACCEPTED as chat-recovered. C17's original contract and DRAFT machine schema remain unrecovered.


## Historical cross-branch evidence (MI-014)
The non-default GENESIS ref `genesis/production-conveyor-v1` contains `VISUAL_BIBLE.md`, blob `247685fac03d3f4980ec4ed1bfa472f5fe5ee5ea`, first located at commit `32472ac6ae9cb8bc66475ccb88e23d72cc8ee65a` (2026-12-16 11:18:34 UTC). It is a substantive human-readable visual production bible: authority order, style selection gates, colour, lighting/materials, environment design, scientific visualisation classes, camera/composition, motion/timing, typography and asset provenance/shot briefs. The same branch's `CHARACTER_BIBLE.md` is blob `c96018763d046dc88575548b3554a43f21c03773` and explicitly says visual canon is NOT YET APPROVED.

This is HISTORICAL adjacent production evidence for the human-readable Visual Bible layer. It does not establish C17 ownership, a machine-readable C17 schema, lifecycle enum or the reported DRAFT contract. C17 remains CHAT-RECOVERED ACCEPTED; original AAPS machine contract remains UNKNOWN. See [AAPS-MI-014](../research/AAPS-MI-014_genesis_production_artifact_source_recovery_2026-12-17.md).
