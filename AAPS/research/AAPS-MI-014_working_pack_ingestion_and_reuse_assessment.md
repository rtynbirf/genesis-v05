# AAPS-MI-014 — GENESIS / RUMU Working Pack Ingestion & Reuse Assessment

**Date:** 2026-12-17  
**Input:** `GENESIS_RUMU_AAPS_working_pack_2026-12-17.zip`  
**Evidence manifest:** [source package manifest](../source_artifacts/genesis-rumu-working-pack-2026-12-17/README.md)  
**Status:** source-ingested assessment; no canonical promotion

## 1. Purpose

Register the four supplied documents as provenance-bearing inputs to the existing AAPS workspace, connect them to current recovery and reuse records, and preserve the source maturity and ownership boundaries.

## 2. Package contents and disposition

| Source | Disposition | Authority |
|---|---|---|
| `AAPS_F31_LIPSYNC_DIALOGUE_ENGINE_v1.0_PROPOSED.md` | Preserve as proposed design evidence; map its interfaces to existing audio, facial, acting and identity capabilities before any implementation | Does not define an accepted cycle or authorize production |
| `AUDIT_SINGULYAR_PR259_2026-12-17.md` | Preserve as dated audit evidence; revalidate claims against the audited PR commit before relying on them | Does not establish current branch/CI/release state |
| `RUMU_VISUAL_BIBLE_v1.1_PROPOSED.md` | Preserve as RUMU project-specific visual specification candidate; link to identity/style mechanisms without transferring ownership | Does not become universal AAPS Visual Bible or replace I74/I75 |
| `README.md` | Preserve as source package index | Descriptive only |

The uploaded archive and all four member hashes are recorded in the source manifest. The source documents' contents and status are not silently rewritten or promoted.

## 3. F31 reuse map — candidate interfaces, not integrations

The proposal names existing AAPS research mechanisms including FE-014, AU-015, ACT-020, CA-019, MO-013, I74 and I75. Treat these as candidate providers/constraints, not as proven runtime dependencies.

| Capability area | Existing AAPS mechanism to inspect | Required next verification |
|---|---|---|
| Phoneme / audio timing and dialogue | AU-015 | Confirm authoritative audio/phoneme representation and timing contract |
| Facial expression and viseme execution | FE-014 | Confirm rig-neutral viseme/expression interface and validation |
| Acting intent and performance continuity | ACT-020 | Confirm ownership of emotional/action intent and handoff format |
| Character rig / performance mapping | CA-019 | Confirm rig adapter boundary; do not bind F31 to one rig implementation |
| Motion coordination | MO-013 | Confirm timing and motion ownership without duplicating facial performance |
| Character identity constraints | I74 | Preserve immutable identity features and allowed variations; original I74 contract remains unavailable |
| Style constraints | I75 | Preserve style identity boundaries; original I75 contract remains unavailable |

No adapter, runtime call, dependency edge, or production schedule is created by this assessment.

## 4. Visual Bible boundary

The RUMU Visual Bible is useful as a concrete project-level visual reference. Its identity/style rules can inform mapping exercises, but ownership remains with RUMU. AAPS may reference and validate project-specific packages through explicit contracts; it must not absorb or overwrite them.

## 5. PR #259 audit boundary

The audit is time-bound. Image-format mismatches, incomplete character sheets, Style Bridge status, door ·64 checks, and workflow observations are claims from that audit's inspected snapshot. Before acting on them, retrieve the exact audited commit and rerun checks on the current target. A prior green CI run does not establish current HEAD health or production acceptance.

## 5.1 Revalidation against current GitHub state (2026-12-17)

The exact audited SINGULYAR head was queried again:
- PR #259 remains **OPEN**, not merged; head branch `feat/s64-rumu-world-of-discovery`, head SHA `e4ba82568bfc52c994dc552a90932dcb63f47a18`, base `rumu`.
- The branch head still resolves to that exact SHA. No newer head was observed in this revalidation.
- GitHub exposes 17 check runs on that SHA: **14 success, 3 skipped, 0 failure, 0 in-progress**. The three skipped runs are `Деплой выкладки на прод`, `pentad`, and `notify-genome`. The commit status endpoint itself reports `pending` with zero legacy statuses; this does not negate the completed check-run results, but it means the aggregate commit status is not a green legacy status.
- The PR body still states that a full visual browser run had not been completed at the time of its update. The existence of a Chromium/offline-shell check run is not, by itself, proof that the full ·64 experience passed all visual, TV, accessibility and human-acceptance criteria.
- No source-file byte-signature re-audit or image repair was performed in SINGULYAR. The dated JPEG/PNG mismatch finding remains an audit claim requiring owner-side verification and correction.

**Revalidation verdict:** the PR/branch identity and check-run snapshot are confirmed unchanged at the inspected SHA. The old audit is still historically relevant, but production/release readiness remains **NOT ESTABLISHED**. No change was made to SINGULYAR, no PR was merged, and no deployment was triggered.

## 6. Relationship to C12 and MCR recovery

This package supplies reuse evidence and project-specific artifacts, not the missing original C12/C13/C14/C16/C17/I74/I75/F28 specifications. The C12 recovery dossier remains explicitly evidence-labelled; the SINGULYAR composition module is historical reuse evidence, not the normative C12 contract.

## 7. Required next work

1. Revalidate PR #259 audit findings against its exact audited SHA and current upstream state.
2. Build an F31 interface matrix with exact inputs/outputs, owners, versions and test evidence from the named provider mechanisms.
3. Check F31 proposal for duplicated responsibilities and resolve boundaries before implementation.
4. Link RUMU-specific identity/style assets through project-scoped references; do not promote them to global AAPS canon.
5. Keep all unverified cycle schemas and production authority UNKNOWN / NOT GRANTED.

## 8. Acceptance criteria for this assessment

- Source archive and member hashes recorded.
- Source maturity preserved.
- Reuse candidates distinguished from verified integrations.
- Project ownership and production authority boundaries explicit.
- No MCR original is claimed recovered.
- No production, release, or merge action performed.
