# C16 — Visual Generation & Reve Production: Recovery Dossier

**Evidence status:** CHAT-RECOVERED acceptance + RECONSTRUCTED responsibility summary  
**AAPS canonical status:** Original specification not recovered

## Recovered statement
REC-002 records C16 as **Visual Generation**, **ACCEPTED / LOCKED**. REC-001 reconstructs the title as “Visual Generation & Reve Production Engine 1.0”, priority Critical, mode Automated + Human Approval. Its responsibility is to generate visual assets against composition, camera, character identity and style constraints, emitting an Approved Visual Asset and Generation Record.

## Supported boundaries
- C16 performs visual embodiment after composition/camera/identity/style constraints are established.
- Character Identity (I74) and Style Identity (I75) are separate acceptance dimensions.
- A local edit to a generated asset triggers a full re-check of affected constraints.
- C17 aggregates approved visual truth; it does not silently rewrite I74/I75.
- Human approval remains required for canon and release decisions.

## Contract recovery
| Element | Evidence | Status |
|---|---|---|
| Name / version | Visual Generation & Reve Production Engine 1.0 | RECONSTRUCTED |
| Status | ACCEPTED / LOCKED | CHAT-RECOVERED |
| Priority / mode | Critical; Automated + Human Approval | CHAT-RECOVERED / reconstructed |
| Inputs | Composition, camera, I74 and I75 constraints named | Partial |
| Outputs | Approved Visual Asset; Generation Record | Partial |
| Operations / schemas | Not recovered | UNKNOWN |
| Validation thresholds | Identity/style checks named, exact rules absent | UNKNOWN |
| Owner / consumer graph | Partial high-level references only | UNKNOWN |

## Non-equivalence and limits
A visual-generation tool or model is not by itself the C16 cycle. No original C16 spec, complete input/output schema, generation-record schema, model/provider policy, retry/recovery semantics or acceptance thresholds have been located in the evidence used here. Do not infer these from vendor capabilities.

## Required next evidence
1. Original C16 specification and immutable source identity.
2. Approved Visual Asset and Generation Record schemas.
3. Exact identity/style gate contracts and local-edit revalidation rules.
4. Human approval and provenance requirements.

**Verdict:** Preserve ACCEPTED / LOCKED as chat-recovered. C16's original machine contract remains UNKNOWN.
