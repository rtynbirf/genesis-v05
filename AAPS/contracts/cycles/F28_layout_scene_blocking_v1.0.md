# F28 — Layout & Scene Blocking Contract v1.0

**Contract ID:** AAPS-F28-CONTRACT  
**Version:** 1.0.0  
**Contract status:** CANONICAL_AUTHORED_BASELINE / PRODUCTION_GATED  
**Historical status:** REGISTERED (reported) remains only in the recovery dossier  
**Authority:** AAPS canonical design baseline under the owner's explicit delegation dated 2026-12-18; newly authored, not a recovered historical original.

## 1. Purpose and boundary

F28 realizes approved composition, camera, storyboard, character-identity and style constraints in a spatial scene and blocking plan. It detects conflicts and escalates them; it does not rewrite upstream authorities.

This contract is newly authored because the original complete F28 specification was not located. It does not prove that the earlier reported registration was valid or that this document was historically registered.

## 2. Inputs

1. C12 Composition Blueprint — required for governed scenes; exact version and digest pinned.
2. C13 Camera Package — required for governed shots; exact version and digest pinned.
3. C14 Storyboard/Animatic Package — required for timing/action continuity; exact version pinned.
4. I74 Character Identity Packages — required for all identified characters; exact versions pinned.
5. I75 Style Identity Package — required for style-constrained scenes; exact version pinned.
6. C17 Visual Bible Release — required when visual canon is declared for the project; exact release pinned.
7. Scene Environment/Asset Catalog — required: stable object IDs, units, coordinate frame, bounds and provenance.
8. Project Layout Profile — required: target application/format, coordinate conventions, scale and permitted tolerances.

Missing required inputs are BLOCKED. Optionality must be explicit in the project profile; it is never inferred by the implementation.

## 3. Outputs

1. Layout Scene Package — immutable scene graph, transforms, units, bounds, layers, object IDs, source references and camera relationship.
2. Blocking Package — character/prop positions, poses, action beats, staging and integer time intervals.
3. Continuity Validation Report — spatial, camera, identity, style and temporal findings.
4. Upstream Conflict/Escalation Record — required whenever a source constraint cannot be satisfied.
5. Layout Change Record — before/after digest, changed entities, reason and affected downstream artifacts.

## 4. Operations

1. ingest_pinned_upstream_contracts
2. normalize_scene_coordinate_system
3. instantiate_scene_entities
4. place_environment_and_props
5. block_characters_and_actions
6. evaluate_camera_and_composition
7. validate_identity_style_and_continuity
8. emit_layout_and_escalations

Operations are logical contract steps, not a requirement to build a new scheduler or scene engine. Existing tools may implement them through adapters. Each operation records input IDs/versions, output IDs/digests, actor/tool identity, timestamp, verdict and failure reason. Retries are idempotent for the same operation ID and identical input digest set.

## 5. Invariants

- F28 is downstream realization; it cannot mutate C12/C13/C14/I74/I75/C17.
- Coordinate system, units, origin, handedness, axis direction and transform order are explicit.
- All entities have stable IDs; transforms and time intervals are finite and valid.
- A violated upstream invariant produces a conflict/escalation, not a silent upstream edit.
- Character identity and style identity are independently validated.
- Camera framing and composition intent are both checked; a camera fit cannot silently violate composition.
- Unknown constraints remain UNKNOWN and block approval when critical.
- No scene object is treated as approved canon solely because it appears in a layout.

## 6. Validation and acceptance

1. All required upstream versions are pinned and compatible.
2. Scene graph is structurally valid; no dangling entity references or invalid transforms.
3. Character scale/identity, camera framing, composition and temporal continuity checks pass.
4. All coordinate and unit conversions are explicit and deterministic.
5. All conflicts have explicit disposition; unresolved critical conflict blocks approval.
6. Layout/scene director approves the exact package digest and dependency set.

Verdicts are PASS, FAIL, UNKNOWN or BLOCKED. PASS requires machine validation and required human approval. A score cannot override a critical failure.

## 7. Interfaces and dependencies

- F28 consumes C12, C13, C14, I74, I75 and C17; it is not an upstream authority.
- Layout Scene Package is a source artifact for downstream scene assembly/animation adapters only after approval.
- A changed upstream digest creates an impact record and revalidation of affected scene entities and shots.

Dependencies are non-executable until both endpoint contracts are ratified and adapter conformance is proven.

## 8. Versioning and lifecycle

MAJOR changes break schema/semantics; MINOR adds backward-compatible optional capabilities; PATCH clarifies without semantic change. Published artifacts are immutable. Supersession is append-only. Lifecycle states: DRAFT, IN_REVIEW, APPROVED, DEPRECATED, REJECTED. Only an authorized human owner may approve a version.

## 9. Security, rights and safety

External references and assets are untrusted until validated. Rights, consent, licensing, privacy and provenance are recorded. Secrets are never embedded. Missing rights or source authority blocks production use.

## 10. Required evidence record

Each operation result contains operation_id, contract_id/version, input_artifacts, output_artifacts, actor, toolchain, UTC start/end, verdict, findings, provenance, approval_ref and idempotency_key. Each artifact binds artifact_id, version, media_type, SHA-256, immutable URI and authority reference.

## 11. Explicit non-goals

F28 does not create a rendering engine, scheduler, task dispatcher, QA engine, asset repository or sign-off service. It defines a contract for existing scene/layout owners.

## 12. Production activation checklist

- [ ] Accountable F28 owner and independent reviewer are assigned for the target production.
- [ ] Layout Scene Package and Blocking Package schemas reviewed.
- [ ] Coordinate conventions and project tolerances supplied.
- [ ] Adapter/tool owners and rights/security reviewed.
- [ ] Independent reviewer approves exact contract version and digest.
- [ ] Production activation is approved for the exact project, contract versions and artifact digests.

**Current verdict:** CANONICAL_AUTHORED_BASELINE; this is the authoritative AAPS v1.0 design contract. Production execution remains BLOCKED until the production activation checklist and adapter conformance pass.
