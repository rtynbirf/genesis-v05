# AAPS-MI-008 — Production Dependency Graph & Cross-System Data Flow

**Date:** 2026-12-17  
**Status:** EVIDENCE-LABELLED BASELINE CREATED; EXECUTABLE DAG AND CROSS-SYSTEM CONTRACTS NOT YET CLAIMED  
**Canonical workspace:** `rtynbirf/genesis-v05/AAPS/`

## 1. Purpose

Build the first traceable dependency/data-flow model from evidence already present in AAPS and GENESIS. This wave deliberately does not turn a partial reconstructed registry into an executable schedule.

## 2. Sources used

| Source | Evidence | Authority / limitation |
|---|---|---|
| `AAPS/registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md` | blob `8542eab247b2503a0b8251b771e0295f65503361` | Partial reconstruction of accepted decisions; not original full registry |
| `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json` | blob `6dde1ad9ed1020e8a4b739859092e610586bef7a` | Product-specific G0–G7 pipeline manifest v1.5 |
| `AAPS/research/AAPS-MI-007_runtime_verification_first_end_to_end_integration.md` | blob `5141a87050a49065320cb5f48475c82ea6589ca1` | Documents source checks and remaining runtime gaps |

## 3. Reconstructed AAPS dependency contour

Supported high-level contour:

`C11 → (C12 + C13) → C14 → F28`

Visual constraint and handoff contour:

`I74 + I75 + C12 → C16 → C17`

F28's reported inputs include C12, C13, C14, I74, I75 and C17. The source registry explicitly warns that exact edge direction, required/optional semantics and version constraints still need reconciliation with the original contracts. Therefore the JSON graph labels these as reconstructed dependencies/constraints, not fully verified executable edges.

## 4. Namespace separation

Three namespaces remain distinct:
- `AAPS_CYCLE`: C11, C12, C13, C14, C16, C17, F28, I74, I75;
- `GENESIS_PRODUCT`: product IDs such as `apo-chemu-001`;
- `GENESIS_GATE`: project gates G0–G7.

GENESIS gate order is not automatically an AAPS cycle graph. No cycle-to-gate mapping is asserted without an artifact/interface contract.

## 5. GENESIS source state

The inspected manifest has three products and eight gate slots per product. The previously checked aggregate across all products was 24 gate records, with 15 PASS, 1 BLOCKED and 8 NOT_STARTED. This is a source-state snapshot only; it is not an AAPS completion percentage and does not establish human signoff.

For `apo-chemu-001`, the current manifest snapshot records G0–G4 as PASS, G5 as BLOCKED, and G6–G7 as NOT_STARTED. The other product gate statuses must be read from the manifest at the pinned blob before any further claims are made; the machine-readable graph therefore leaves those arrays unresolved rather than guessing.

## 6. Machine-readable baseline

File: `AAPS/architecture/production_dependency_graph.v0.1.0.json`

It contains:
- provenance-labelled nodes and edges;
- explicit namespace declarations;
- product-specific gate slots;
- null durations;
- no execution authority;
- no scheduling enabled;
- explicit limitations and unresolved fields.

## 7. COMMONS reuse boundary

COMMONS TaskGraph remains the sole candidate for generic DAG mathematics, pinned at `7e2020a686d4e167aefd5b1be296558574d8091d`. MI-008 does not yet pass this graph into the solver because:
- the recovered AAPS registry is partial;
- some edge semantics are still reconstructed;
- duration metadata is absent;
- no AAPS-owned adapter contract test has run against the pinned COMMONS checkout.

Next step: promote only edges backed by canonical cycle contracts into a validated dependency-only TaskGraph fixture. Do not assign zero durations to unknown work or publish critical-path ETAs.

## 8. Acceptance criteria for this wave

- [x] Partial registry source and blob SHA recorded.
- [x] Existing high-level dependency contour transcribed with provenance labels.
- [x] GENESIS product and gate namespaces separated from AAPS cycle IDs.
- [x] Unknown durations and unverified edges remain explicit.
- [x] Machine-readable graph baseline created.
- [ ] Original full Master Cycle Registry recovered and reconciled.
- [ ] Artifact producer/consumer contracts verified against source specs.
- [ ] COMMONS adapter contract test executed against pinned commit.
- [ ] Cross-system data path validated from clean checkout.

## 9. Decision

This is an evidence-labelled architecture baseline, not a production scheduler. No GENESIS file or gate was changed. No render, upload, release, or production mutation was triggered.
