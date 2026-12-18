# G4 / G5 Review Policy Decision

**Status:** Architectural decision  
**Date:** 2026-12-18  
**Scope:** EP001 `apo-chemu-001` and future episodes

## Decision

**Add `apo-chemu-001:G4` and `apo-chemu-001:G5` to `review_required`.**

They must not remain pure automated PASS without independent human (or designated independent agent) sign-off.

## Rationale

Current observed state:

- G4 (Sound) is marked PASS while sound-engineer `signoff` is empty.
- G5 (Animatic) is marked PASS while the animatic report explicitly states that the adult is not depicted, yet the gate criteria require a visible adult in experiment scenes.

This creates false confidence. G6 (Final acceptance) then becomes the only remaining human gate and inherits unresolved contradictions.

## Consequences of this decision

1. G4 and G5 become blocking until independent review/sign-off is recorded.
2. G6 cannot be considered ready while G4 or G5 lack proper evidence.
3. `validate_pipeline.py` and any Production Watcher must treat missing required sign-off as failure (or at least non-PASS), not as silent success.
4. Documentation and pipeline status must stay honest: no automatic promotion to PASS when human evidence is required and missing.

## Required evidence for G4

- Approved audio balance / mix sign-off by the designated sound owner.
- Clear record of who approved and when.

## Required evidence for G5

- Either:
  - the adult is visible in the animatic according to the gate criteria, **or**
  - an explicit, versioned exception is approved and recorded.
- Independent review of the animatic against the written G5 checklist.

## Implementation notes

- Update `PRODUCTION_PIPELINE.json` / gate definitions so that G4 and G5 require review evidence.
- Update any status reporters and the daily audit to surface missing sign-offs as blockers.
- Do not lower the criteria to match the current incomplete artifacts; raise the artifacts (or record a formal exception).

## Related

- See also `docs/BRANCH_PROTECTION_SETUP.md` for repository-level enforcement.
- G6 remains the final human acceptance gate and must not be used to paper over missing G4/G5 evidence.
