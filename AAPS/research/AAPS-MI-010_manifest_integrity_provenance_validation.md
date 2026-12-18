# AAPS-MI-010 — Manifest Integrity & Provenance Validation

**Date:** 2026-12-18  
**Status:** IMPLEMENTED ON BRANCH; LOCAL EXECUTION AND CI EVIDENCE PENDING  
**Scope:** AAPS dependency graph, artifact ownership map, and read-only GENESIS gate snapshot.

## 1. Defect closed

The dependency graph contained two records for the same C14 → F28 endpoint pair. They represented two distinct evidence classes: the accepted high-level sequence and the reported F28 input contract. The records are now represented as one edge with both evidence classes preserved in evidence_classes; no provenance claim was discarded.

## 2. Implemented validator

Added AAPS/validation/validate_aaps_manifests.py. It checks:
- unique node IDs and valid edge endpoints;
- unique dependency endpoint pairs and non-empty evidence classes;
- acyclic dependency graph;
- execution authority and scheduling remain disabled;
- graph source file Git blob SHAs match the pinned values;
- GENESIS product/gate IDs and recorded statuses match the source pipeline;
- artifact IDs are unique;
- artifact paths resolve inside the repository, including directory and wildcard records;
- missing files, path traversal and stale source evidence fail closed.

The validator is read-only. It does not update gate state, assign durations, run a scheduler, or authorize production execution.

## 3. Regression coverage

Added 10 stdlib-only tests covering valid input, duplicate nodes, dangling edges, duplicate edges, cycles, execution-authority escalation, missing artifacts, path traversal, wildcard paths, gate-state drift and source-SHA drift.

## 4. CI

Added a path-filtered GitHub Actions workflow that runs the unit tests and validates the live repository manifests on relevant pull requests and pushes to main.

## 5. Acceptance

- [x] Preserve both provenance classes while removing duplicate endpoint representation.
- [x] Add dependency graph structural checks.
- [x] Add source SHA and gate snapshot drift checks.
- [x] Add artifact path containment and existence checks.
- [x] Add regression tests and CI workflow.
- [ ] Execute tests and validator in a clean checkout.
- [ ] Observe CI on the exact branch HEAD.
- [ ] Merge only after all checks pass and normal review requirements are satisfied.

## 6. Limitations

This validates the current evidence-labelled baseline; it does not recover the original Master Cycle Registry, prove artifact content quality or rights, verify clean production builds, or convert the graph into an executable schedule.
