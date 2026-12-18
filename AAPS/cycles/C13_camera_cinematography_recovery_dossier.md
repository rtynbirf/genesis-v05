# C13 — Camera & Cinematography: Recovery Dossier

**Evidence status:** CHAT-RECOVERED acceptance + RECONSTRUCTED responsibility summary  
**AAPS canonical status:** Original specification not recovered

## Recovered statement
REC-002 records C13 as **Camera**, **ACCEPTED / LOCKED**. REC-001 uses the reconstructed title “Camera & Cinematography Engine (exact canonical title to reconcile)” and says C13 formalizes camera and cinematographic decisions before storyboard/animatic.

## Supported boundaries
- C12 and C13 are distinct upstream concerns; the recovered high-level contour places both before C14.
- C14 is the temporal staging / storyboard / animatic cycle.
- F28 consumes a Camera Package from C13 in the reconstructed handoff summary.
- Downstream systems must preserve the approved Camera Package; a conflict is escalated to C13 rather than silently changing camera decisions.

## Contract recovery
| Element | Evidence | Status |
|---|---|---|
| Name | Camera; reconstructed title above | Partial |
| Status | ACCEPTED / LOCKED in retained conversation | CHAT-RECOVERED |
| Purpose | Camera/cinematography decisions before C14 | RECONSTRUCTED |
| Inputs / outputs | Camera Package is named downstream | UNKNOWN / partial |
| Operations / ordering | Not recovered | UNKNOWN |
| Validation / acceptance | Not recovered | UNKNOWN |
| Owner / version policy | Not recovered | UNKNOWN |
| Exact C12/C14 interfaces | High-level sequence only | UNKNOWN |

## Non-equivalence and limits
No complete C13 specification, machine contract, Camera Package schema, shot/lens/framing field definitions, or acceptance thresholds are present in REC-001/REC-002. Do not fill these from general cinematography practice. The C13 → C14 and C13 → F28 edges remain high-level reconstructed relationships, not an executable dependency contract.

## Required next evidence
1. Original C13 specification with immutable repository/path/commit/blob.
2. Camera Package schema and version rules.
3. Exact operations, validation and acceptance criteria.
4. Producer/consumer contract with C12, C14 and F28.

**Verdict:** Preserve ACCEPTED / LOCKED as a chat-recovered historical status. C13's original contract remains UNKNOWN.
