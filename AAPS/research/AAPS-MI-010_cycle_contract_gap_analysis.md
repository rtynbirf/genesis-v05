# AAPS-MI-010 — AAPS Cycle Contract Gap Analysis & Cross-System Boundary

**Date:** 2026-12-17  
**Status:** EVIDENCE-BASED BASELINE; ORIGINAL MCR AND FULL CYCLE CONTRACTS NOT RECOVERED  
**Workspace:** `rtynbirf/genesis-v05/AAPS/`

## 1. Purpose

Record what can and cannot currently be stated about artifact producers, consumers, and cross-system boundaries. This document is intentionally conservative: it does not convert reconstructed descriptions into executable interface contracts.

## 2. Evidence and authority

| Evidence | Immutable locator | What it supports | What it does not support |
|---|---|---|---|
| MCR reconstruction | `AAPS/registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md`, blob `8542eab247b2503a0b8251b771e0295f65503361` | Reconstructed cycle responsibilities, high-level contour, selected reported inputs/outputs and architectural laws | Canonical registry, exact schemas, full operation lists, required/optional semantics |
| Existing artifact ownership map | `AAPS/contracts/artifact_ownership_interface_map.v0.1.0.json`, blob `e17e3593848dcff8721aa588619ff44b9ef79850` | Scoped GENESIS episode-001 artifact identities, custody, producers, consumers, acceptance boundaries and unresolved AAPS cycle mappings | Not canonical AAPS cycle schemas |
| Dependency baseline | `AAPS/architecture/production_dependency_graph.v0.1.0.json`, blob `d4b1be8d6278de833ddde9a46981d1b9c5273a83` | Explicitly evidence-labelled nodes/edges and namespace separation | Executable DAG or release schedule |
| GENESIS pipeline | `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`, blob `6dde1ad9ed1020e8a4b739859092e610586bef7a` | Product IDs, G0–G7 gate records, statuses, evidence references, signoff field | AAPS cycle-to-gate mapping or verified existence/content of every evidence file |
| GENESIS adapter | `AAPS/integrations/genesis/read_only_adapter.py`, blob `e3bcc5ca5d0d88b1f4651b89aeac8e864431d34b` | Current normalization behavior and observation schema | Production approval or mutation capability |
| COMMONS SPEC-0011 | `rtynbirf/commons@7e2020a686d4e167aefd5b1be296558574d8091d` | Generic DAG API and pure planning boundary | AAPS domain semantics or task execution authority |

## 3. Reconstructed AAPS artifact ownership matrix

The following table separates stated responsibilities from unresolved interface details. "Producer" and "consumer" labels below are reconstructed from accepted prior decisions, not verified canonical schema declarations.

| Cycle / system | Reconstructed responsibility | Artifact / handoff named in available evidence | Consumer / relationship | Contract status |
|---|---|---|---|---|
| C11 | Upstream story / narrative input; canonical title unknown | Story/scene intent (name and schema unknown) | C12 and C13 are reported successors | RECONSTRUCTED; source spec missing |
| C12 | Composition Design Engine; formalizes composition before visual embodiment | Composition Blueprint | C14 and C16; F28 also lists C12 as an input | ARTIFACT NAME RECOVERED; schema and version rules unknown |
| C13 | Camera & Cinematography Engine; canonical title to reconcile | Camera Package (referenced by C14) | C14 and F28 | ARTIFACT NAME RECOVERED; schema unknown |
| C14 | Storyboard & Animatic Production | Animatic Package; production handoff; detailed list of 13 outputs reported but not recovered | F28 | PARTIAL; exact artifact inventory and contracts missing |
| I74 | Character Identity Management | Character ID, Immutable Features, Allowed Variations / approved identity package | C16 and F28 | ARCHITECTURAL LAWS RECOVERED; schema and field-level validation missing |
| I75 | Style Identity Management | Versioned Style Identity Package | C16 and F28 | ARCHITECTURAL LAWS PARTIAL; full six-rule text and schema missing |
| C16 | Visual Generation & Reve Production Engine | Approved Visual Asset; Generation Record | C17; C16 checks I74/I75 and C12 constraints | ARTIFACT NAMES RECOVERED; schemas and status transitions unknown |
| C17 | Visual Bible; canonical visual truth assembly | Human-readable and machine-readable Visual Bible; asset lifecycle labels Reference/Candidate/Approved/Deprecated/Rejected | F28 consumes C17 as reported input | LIFECYCLE LABELS REPORTED; exact enum/schema/version policy missing |
| F28 | Layout & Scene Blocking Engine | Layout Scene Package; environment/character/prop/camera layout; blocking; continuity and validation reports | Downstream animation was named as F29 proposal | REGISTERED REPORTED; exact operation and output schemas missing |
| F29 | Character Animation Engine | No verified artifact | Proposed successor to F28 | PROPOSED ONLY; not accepted |

### Interpretation rules

- An artifact name is not an interface contract.
- A reported input does not establish whether the field is required, optional, conditional, or version-compatible.
- A downstream consumer does not gain authority to mutate upstream locked identity/style packages.
- Human approval remains a distinct field/state; generated or validated output is not automatically approved.
- A local edit to a C16 asset reportedly triggers a full re-check; the exact validation profile and evidence record are not recovered.
- C17 consolidates visual truth but must not silently rewrite I74/I75 source packages.

## 4. Cross-system contract matrix

| Boundary | Verified source contract | AAPS-side behavior | Missing proof / restriction |
|---|---|---|---|
| GENESIS pipeline → AAPS observation | GENESIS schema `genesis-production-pipeline`, version 1.5; product objects; ordered G0–G7 gates; statuses PASS/FAIL/BLOCKED/NOT_STARTED; evidence path strings; signoff nullable | Existing adapter emits `aaps.genesis-observation/0.1.0`, preserving source metadata, product/gate states and signoff separately | Adapter tests and clean-checkout smoke test still need to run against exact current checkout; evidence paths are references, not verified files |
| AAPS cycles → GENESIS gates | None located | No mapping emitted | Prohibited to infer from gate ordering or similar labels; needs explicit producer/consumer artifact contract and named owner |
| AAPS dependency model → COMMONS TaskGraph | COMMONS `TaskGraph.add`, `TaskGraph.dep`, `makespan`; pure planning API | Candidate read-only adapter consumes explicit caller-supplied nodes, edges and durations | Must not infer graph from partial MCR; durations need provenance and units; contract tests against pinned upstream checkout remain required |
| COMMONS → production execution | No execution API established by SPEC-0011 | No dispatch, run-history write or production mutation | Execution requires a separately approved adapter and authorization contract |
| AAPS visual artifacts → GENESIS production evidence | No verified schema or mapping located | No files copied, linked or promoted | Must specify artifact ID, immutable version/hash, evidence locator, producer, consumer, validator, signoff and retention semantics first |

## 5. Required contract fields before executable integration

Every artifact edge must be backed by a contract containing, at minimum:

1. Stable artifact type ID and schema version.
2. Producer cycle/system and producing operation.
3. Consumer cycle/system and consuming operation.
4. Required/optional/conditional semantics, including condition expression where applicable.
5. Immutable source identity: repository, path or object locator, commit/version, and content hash.
6. Validation rules and validator version.
7. Identity/style/version constraints where relevant.
8. Lifecycle state and who may transition it.
9. Human approval/signoff semantics, separate from automated QC.
10. Failure, rejection, supersession and rework behavior.
11. Evidence retention and provenance requirements.
12. Whether the edge is informational, a prerequisite, a constraint, or an authorization dependency.

No edge should be promoted to executable scheduling until all required fields are known and reviewed.

## 6. MCR recovery status

The currently inspected AAPS workspace contains the reconstruction dossier, evidence-labelled graph baseline, and the scoped GENESIS artifact ownership map; it does not contain the original full Master Cycle Registry. The available connected GitHub repository set surfaced during this pass includes `genesis-v05`, `runtime-protocol`, and `nemoy-svidetel`; code search against the latter two did not return usable results in this session. This is not proof that the original registry does not exist elsewhere (other repositories, private/unconnected repositories, branches, local files, or prior attachments remain possible).

Therefore:
- original MCR status = NOT LOCATED in inspected sources;
- reconstructed MCR status = PARTIAL;
- canonical promotion = BLOCKED;
- executable AAPS DAG = NOT AUTHORIZED;
- production execution = OUT OF SCOPE.

## 7. Exact next evidence required

1. Original full MCR file or export, including repository/path/version and commit/hash.
2. Full canonical specifications for C12, C13, C14, C16, C17, I74, I75 and F28.
3. The complete verbatim six I75 architectural laws.
4. C14's reported 13-output artifact list and 12-operation definitions.
5. C17's machine contract, lifecycle enum and versioning rules.
6. F28's operation list, full acceptance criteria and exact input optionality.
7. Producer/consumer mappings between AAPS artifacts and any GENESIS evidence fields, if such mappings are intended.

## 8. Decision

This document is a reconciliation baseline only. It adds no new accepted cycle, artifact schema, dependency edge, duration, approval, or production permission. Keep the MCR reconstruction non-canonical and keep the COMMONS integration dependency-only until the missing source contracts are supplied and independently reviewed.
