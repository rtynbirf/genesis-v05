# AAPS-ADR-014 — Intake boundaries for RUMU working-pack artifacts

**Date:** 2026-12-17  
**Status:** RECORDED / NON-EXECUTABLE  
**Branch:** `aaps/source-search-reconciled-current-main-2026-12-17`

## Decision

Intake the three substantive documents in the GENESIS/RUMU/AAPS working pack into AAPS as source-attributed research records, while preserving their original statuses and ownership boundaries.

1. F31 Lip Sync & Dialogue Engine remains **PROPOSED** and is not admitted as an approved MCR cycle.
2. RUMU Visual Bible v1.1 remains a **PROPOSED project-owned visual contract**. Its semantic authority remains the RUMU consolidated bible in SINGULYAR.
3. The PR #259 audit remains a **dated read-only evidence snapshot**. Its CI and branch claims apply only to the recorded HEAD and audit time.
4. AAPS may map interfaces and consume approved versioned artifacts through explicit adapters; it does not take ownership of GENESIS/RUMU assets or SINGULYAR product architecture.
5. No production execution, PR merge, release approval or MCR promotion follows from this intake.

## Provenance

All three source files came from `GENESIS_RUMU_AAPS_working_pack_2026-12-17.zip`, SHA-256:
`ca6968f259066dada8650bd9cc61bf54739192d234abcc655bae7ab0352cada7`.

The repository records created from the package are integration/intake records, not byte-identical copies of the source documents. The original ZIP remains the exact source bundle.

## Required follow-up

- Verify current SINGULYAR PR #259 and branch state before relying on the dated audit.
- Resolve JPEG/PNG mismatch in the owning SINGULYAR branch, not by modifying AAPS copies.
- Complete RUMU's style-bridge and character-sheet acceptance under its own owner.
- Validate FE-014/AU-015/ACT-020/CA-019/MO-013 interface schemas before F31 implementation.
- Compare F31 dependencies against canonical C12/C13/C14/I74/I75 contracts when authoritative source documents are available.
