# F28 — Layout & Scene Blocking: Recovery Dossier

**Evidence status:** CHAT-RECOVERED registration report + RECONSTRUCTED responsibility summary  
**AAPS canonical status:** Original specification not recovered

## Recovered statement
REC-002 records F28 as **Layout & Blocking**, **REGISTERED (по предыдущей записи)**. REC-001 reconstructs the title as Layout & Scene Blocking Engine 1.0, priority L3, execution with human approval.

## Recovered responsibility and handoff
- Layout, environment/character/prop/camera placement and blocking.
- Continuity and validation reports.
- Recovered inputs: C12, C13, C14, I74, I75 and C17.
- Recovered outputs: Layout Scene Package; environment, character, prop and camera layout; blocking; continuity and validation reports.
- F28 preserves upstream composition, camera, animatic, Character Identity and Style Identity.
- If an upstream constraint is violated, escalation returns to C12/C13/C14/I74/I75 rather than silently rewriting the source.

## Contract recovery
| Element | Evidence | Status |
|---|---|---|
| Name / version | Layout & Scene Blocking Engine 1.0 | RECONSTRUCTED |
| Status | REGISTERED based on previous record | CHAT-RECOVERED / REPORTED |
| Priority / mode | L3; execution with human approval | RECONSTRUCTED |
| Inputs | C12, C13, C14, I74, I75, C17 | RECONSTRUCTED |
| Outputs | Layout Scene Package and listed layout/blocking/report artifacts | RECONSTRUCTED |
| Operations / schemas | Not recovered | UNKNOWN |
| Acceptance criteria | Not recovered | UNKNOWN |
| Exact optionality / dependency rules | Not recovered | UNKNOWN |

## Non-equivalence and limits
REGISTERED is a reported prior status, not independent verification against the original registry. The high-level input/output list is not a complete machine contract. Do not infer operation order, optionality, layout coordinate schema, continuity thresholds or approval transitions.

## Required next evidence
1. Original F28 specification and immutable source identity.
2. Layout Scene Package and Character Blocking Package schemas.
3. Exact operations, validation and acceptance rules.
4. Upstream escalation and downstream handoff contracts.

**Verdict:** Preserve REGISTERED (reported) only. F28's original contract remains UNKNOWN.
