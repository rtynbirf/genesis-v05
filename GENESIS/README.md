# GENESIS — birth, emergence and becoming

GENESIS is a process, not a catalogue. Its governing question is not only **what exists**, but **what arises, interacts, changes, becomes understandable, is tested, is transmitted, is reconfigured and generates what follows**.

## Architecture
- [Emergence Ontology v1.0](architecture/GENESIS_EMERGENCE_ONTOLOGY.v1.0.md) — five foundational dynamics (возникать, различаться, взаимодействовать, изменяться, повторяться) plus seven secondary operations; non-linear causal semantics.
- [Machine contract v1.0](architecture/GENESIS_EMERGENCE_CONTRACT.v1.0.json) — machine-readable invariants.
- [Emergence trace validator](architecture/validate_emergence_trace.py) — checks the bounded scenario pilot.
- [Causal event graph runtime](architecture/emergence_event_graph.py) — append-only JSONL reference runtime with parallel branches, multi-parent joins and explicit TRANSMIT for cross-process causality.
- [Event schema](architecture/GENESIS_EVENT_SCHEMA.v1.0.json) and [append-only event ledger](production/apo-chemu/GENESIS_EVENT_LEDGER.v1.1.jsonl) — record scenario transformations as events, not just static inventory.

## Production
The current «А ПОЧЕМУ?» scenario pilot maps the operators to EP001–EP003 in [GENESIS_EMERGENCE_TRACE.v1.0.json](production/apo-chemu/GENESIS_EMERGENCE_TRACE.v1.0.json). The trace is an interpretation layer and does not change scientific/safety approvals or G0–G7 sign-offs.

## Architectural boundaries
- AAPS Emergent Production Fabric composes alternative task graphs; it does not prescribe a universal sequence.
- WTIE and other engines are capabilities, not the whole GENESIS ontology.
- Existing project gates retain their authority.
- Evidence and event history are append-only; unknown remains unknown.

Historical event ledger v1.0 is retained unchanged; v1.1 is the current scenario-event projection after canonical EP003 screenplay reconciliation. Scenario-design events are not runtime observations. Runtime events use the separate causal event graph API and must carry their own evidence and verification state.
