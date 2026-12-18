# C12 — Composition Design Contract v1.0

**Contract ID:** AAPS-C12-CONTRACT  
**Version:** 1.0.0  
**Contract status:** CANONICAL_AUTHORED_BASELINE / PRODUCTION_GATED  
**Historical status:** retained separately in the recovery dossier; this document does not rewrite it  
**Authority:** AAPS canonical design baseline under the owner's explicit delegation dated 2026-12-18; newly authored, not a recovered historical original  
**Effective use:** canonical for AAPS architecture and design from 2026-12-18; production execution remains gated by implementation conformance and project-specific approval.

## 1. Purpose and boundary

Преобразует драматургическое намерение и ограничения проекта в проверяемый план визуальной композиции до выбора камеры и генерации изображения.

This contract defines the AAPS design baseline for C12. It is newly authored because the original complete specification was not located in the inspected source set. It MUST NOT be cited as evidence that an earlier original C12 document existed. The historical recovery dossier and status record remain unchanged.

## 2. Inputs

1. Narrative Intent Package — required: beat, subject, emotional intent, action, continuity anchors.
2. Project Visual Constraints — required: canvas/aspect ratio, target medium, safe areas, accessibility constraints.
3. Reference Set — optional: references with source, rights, authority and intended use.

Every input is an immutable reference to an identified artifact version. Missing required input is BLOCKED, never silently defaulted. An optional input may be omitted only when its omission does not invalidate a declared constraint.

## 3. Outputs

1. Composition Blueprint — immutable versioned artifact with subject/focal hierarchy, spatial zones, negative-space intent, scale relationships, visual balance, aspect ratio and constraints.
2. Composition Validation Report — deterministic findings, warnings, unresolved assumptions and reviewer disposition.
3. Composition Change Record — changed fields, reason and impacted downstream artifacts.

Outputs are immutable, content-addressed artifacts. Revisions create a new version and preserve the prior artifact and review history.

## 4. Operations

1. intake_intent
2. normalize_constraints
3. decompose_visual_hierarchy
4. allocate_spatial_zones
5. define_focal_and_negative_space
6. resolve_reference_authority
7. validate_composition
8. publish_blueprint

Operations are a logical contract sequence, not a mandate to create a new runtime or engine. Existing owner systems may implement them through adapters. Each operation records input IDs/versions, output IDs/digests, actor/tool identity, timestamp, result and failure reason. Retry must be idempotent for the same operation ID and identical input digest set.

## 5. Invariants

1. Composition intent is distinct from camera parameters, layout execution and rendered pixels.
2. Every visual constraint is MUST, SHOULD or MAY and carries a source or is marked AUTHORING_ASSUMPTION.
3. The Blueprint uses normalized canvas coordinates [0,1] and declares coordinate origin, axis direction and safe-area convention.
4. No reference is canon without authority, version and rights metadata.
5. Constraint conflicts are reported; the engine does not silently choose a winner.

Common invariants:
- UNKNOWN is not PASS; BLOCKED is not success; a score is not proof.
- Machine validation and human approval are separate evidence types.
- Approval is never inferred from file existence, CI success, a status label or a generated artifact.
- No downstream cycle may mutate an upstream source-of-truth artifact.
- Every accepted artifact binds exact source versions and SHA-256 digests of evaluated bytes.
- All timestamps are UTC; media timing uses explicit integer frames/ticks and a declared timebase.

## 6. Validation and acceptance

1. All required intent fields exist or are explicitly unresolved; unresolved critical fields block approval.
2. All spatial values are finite and within declared coordinate space.
3. Exactly one primary focal target unless the brief explicitly declares a multi-focal composition.
4. Every constraint has provenance and severity.
5. Human composition approval is recorded before downstream lock.

Verdicts are PASS, FAIL, UNKNOWN or BLOCKED. PASS requires all mandatory machine checks and required human approvals. FAIL records a violated invariant. UNKNOWN means evidence is insufficient. BLOCKED means a prerequisite, authority or required approval is missing. A partial score MUST NOT promote UNKNOWN/BLOCKED to PASS.

## 7. Interfaces and dependencies

- C12 -> C14: storyboard uses composition blueprint as visual-intent constraint.
- C12 -> C16: generation brief may consume composition blueprint as a non-destructive constraint.
- C12 -> F28: layout realizes approved spatial intent; it cannot rewrite the source blueprint.

Dependencies are contract references, not permission to dispatch work. Each consuming artifact records the exact producer version and digest. A breaking upstream change creates an impact record and revalidation requirement for dependent artifacts.

## 8. Versioning and lifecycle

- MAJOR: incompatible schema, semantics, invariant or acceptance change.
- MINOR: backward-compatible capability or optional-field addition.
- PATCH: clarification or non-semantic correction.
- Published artifacts are immutable; supersession is append-only.
- Lifecycle values: DRAFT, IN_REVIEW, APPROVED, DEPRECATED, REJECTED.
- Only an authorized human owner may approve a contract version. A code owner or CI service cannot self-approve.

## 9. Security, rights and safety

External references, model outputs and uploaded assets are untrusted until validated. Rights, consent, licensing, privacy and provenance are recorded at the artifact boundary. Secrets are never embedded in contract artifacts. Provider-specific execution must occur behind an adapter with explicit capabilities, policy and audit record. Missing rights/consent blocks production use.

## 10. Required evidence record

Every operation result MUST contain: operation_id, contract_id, contract_version, input_artifacts[], output_artifacts[], actor, toolchain, started_at, completed_at, verdict, findings[], provenance[], approval_ref (nullable only before human approval), and idempotency_key. Each artifact record contains artifact_id, version, media_type, sha256, immutable_uri and authority_ref.

## 11. Explicit non-goals

This contract does not create a new rendering engine, image model, scheduler, task dispatcher, QA engine, asset repository, messaging system or sign-off service. It defines interfaces and acceptance semantics; implementation is delegated to verified existing owners where available.

## 12. Production activation checklist

- [ ] Accountable cycle owner and independent reviewer are assigned for the target production.
- [ ] Artifact schemas and producer/consumer mappings are reviewed.
- [ ] Numeric thresholds and project-specific tolerances are supplied where required; none are invented by this baseline.
- [ ] Security/rights review completed for applicable inputs and outputs.
- [ ] Independent reviewer approves exact contract version and digest.
- [ ] Production activation is approved for the exact project, contract versions and artifact digests.

**Current verdict:** CANONICAL_AUTHORED_BASELINE; this is the authoritative AAPS v1.0 design contract. Production execution remains BLOCKED until the production activation checklist and adapter conformance pass.
