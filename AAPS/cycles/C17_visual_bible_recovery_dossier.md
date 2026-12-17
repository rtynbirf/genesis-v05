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
