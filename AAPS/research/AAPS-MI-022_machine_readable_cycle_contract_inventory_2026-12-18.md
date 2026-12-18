# AAPS-MI-022 — Machine-Readable Cycle Contract Inventory

**Date:** 2026-12-18  
**Status:** IMPLEMENTED / CI VERIFICATION PENDING  
**Authority:** Non-canonical recovery inventory; original Master Cycle Registry remains unlocated.

## Delivered
- `AAPS/registry/cycle_contract_inventory.v0.1.0.json`: 11 cycle records, evidence classes, contract maturity and 11 high-level dependency edges.
- `AAPS/tools/validate_cycle_inventory.py`: validator for provenance, controlled status vocabulary, duplicate IDs, edge references and non-executable edge policy.
- `AAPS/tests/test_cycle_inventory.py`: six regression tests.
- CI invokes the new validator and test suite.

## Important boundaries
Accepted statuses are explicitly labelled CHAT-RECOVERED, not source-verified. F28 remains REGISTERED (reported); F29 remains PROPOSED. Original specifications remain UNKNOWN. Dependency edges are reconstructed, non-executable and have UNKNOWN contracts. No canonical claim is made.

## Next
Recover exact source contracts and artifact schemas; only then promote an individual edge to an executable interface under explicit approval.
