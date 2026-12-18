# AAPS-MI-023 — Quality Intelligence Reuse & Human-Approval Integration

**Date:** 2026-12-18  
**Status:** SOURCE-VERIFIED PARTIAL / ADAPTER HARDENED  
**Authority:** AAPS integration map only; GENESIS and SINGULYAR retain their source ownership.

## Implemented in this increment
- Hardened `AAPS/integrations/genesis/quality_evidence_adapter.py`: each normalized observation now includes SHA-256 of the exact report bytes; inconsistent declared totals force UNKNOWN even if parsed rows include FAIL.
- Added regression coverage for source checksum, the actual GENESIS visual-QC table shape and inconsistent totals.
- Added machine-readable reuse map at `AAPS/registry/quality_mechanism_reuse_map.v0.1.0.json`.

## Verified reuse boundaries

| Capability | Existing owner | AAPS integration |
|---|---|---|
| G0–G7 production gates and signoff | GENESIS | Read-only state projection; never infer signoff from PASS |
| V01–V10 project validator | GENESIS | Normalize recorded report; GENESIS remains executor/authority |
| Visual QC | GENESIS production QC | Ingest report with scope, inspector and revision provenance |
| Audio QC | GENESIS production QC | Ingest report with method, metrics, tolerances and caveats |
| Human notification / review request / consent | SINGULYAR Adapter OS | Use its probe/prepare/send/getStatus/cancel contract |
| Object transfer and byte integrity | SINGULYAR ТКАНЬ | Transfer evidence objects; transport does not parse or judge payload |
| Cross-cycle evidence view | AAPS | Read-only projection, source hash and links |

SINGULYAR ТКАНЬ explicitly separates meaning from transport and object from representation. Its protocol validates envelopes, not payload semantics; SHA-256 proves byte identity, not correctness. The human communication adapter contract requires consent before send and exposes observable state and cancellation.

## Critical semantic constraints
1. Technical PASS is not human acceptance.
2. Historical reports are not live health.
3. Unknown formats and inconsistent totals are UNKNOWN.
4. A report hash identifies report bytes, not the media assets the report discusses.
5. Quality domains remain separate; no scalar score may hide a FAIL or missing evidence.
6. AAPS does not mutate GENESIS gates, source reports, release manifests or production assets.
7. Approval/notification is routed through SINGULYAR only with explicit consent.

## Source evidence
- `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md`
- `GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py`
- `GENESIS/production/apo-chemu/assets/release/ep001/qc/agent_visual_qc.md`
- `GENESIS/production/apo-chemu/assets/release/ep001/qc/agent_sound_qc.md`
- `rtynbirf/singulyar@rumu: БИБЛИОТЕКИ/ткань/README.md`, `протокол.mjs`, `целостность.mjs`
- `rtynbirf/singulyar@rumu: ДОКУМЕНТЫ/ПОЛИМАТ_ВИТОК_3/СВЯЗЬ_ЧЕЛОВЕКА/v1.0-final/spec/04-ADAPTER-CONTRACT.md`

## Explicitly not claimed
Motion-QC ownership, cross-project portability, exact QC-report-to-media hash binding, universal root-cause analysis and autonomous repair remain unaudited or unproven. No new QA engine or autonomous repair agent is created.
