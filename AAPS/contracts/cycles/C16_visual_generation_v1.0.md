# C16 — Visual Generation & Asset Production Contract v1.0

**Contract ID:** AAPS-C16-CONTRACT  
**Version:** 1.0.0  
**Contract status:** CANONICAL_AUTHORED_BASELINE / PRODUCTION_GATED  
**Historical status:** retained separately in the recovery dossier; this document does not rewrite it  
**Authority:** AAPS canonical design baseline under the owner's explicit delegation dated 2026-12-18; newly authored, not a recovered historical original  
**Effective use:** canonical for AAPS architecture and design from 2026-12-18; production execution remains gated by implementation conformance and project-specific approval.

## 1. Purpose and boundary

Производит визуальные кандидаты по утверждённым композиционным, камерным, character-identity и style-identity ограничениям; превращает генерацию в доказуемый asset lifecycle.

This contract defines the AAPS design baseline for C16. It is newly authored because the original complete specification was not located in the inspected source set. It MUST NOT be cited as evidence that an earlier original C16 document existed. The historical recovery dossier and status record remain unchanged.

## 2. Inputs

1. Generation Brief — required: prompt/intent, target dimensions, shot/scene context and deliverable class.
2. C12 Composition Blueprint — required when composition-constrained; exact version pinned.
3. C13 Camera Package — required when camera-constrained; exact version pinned.
4. I74 Character Identity Package — required for any identified character; exact version pinned.
5. I75 Style Identity Package — required for any style-constrained asset; exact version pinned.
6. Provider/Model Capability Profile — required: model/provider/version, parameters and policy; never inferred from provider name.

Every input is an immutable reference to an identified artifact version. Missing required input is BLOCKED, never silently defaulted. An optional input may be omitted only when its omission does not invalidate a declared constraint.

## 3. Outputs

1. Visual Asset Candidate — immutable bytes with SHA-256, media type, dimensions, color profile and asset ID.
2. Generation Record — exact inputs, provider/model/version, parameters, seed if available, timestamp, toolchain, source references, outputs and digest.
3. Validation Report — technical integrity, composition, camera, I74, I75 and rights checks.
4. Approved Visual Asset — only after human approval; immutable reference to candidate digest and review event.

Outputs are immutable, content-addressed artifacts. Revisions create a new version and preserve the prior artifact and review history.

## 4. Operations

1. validate_generation_brief
2. resolve_and_pin_constraints
3. check_rights_and_policy
4. execute_generation_provider
5. capture_generation_provenance
6. run_technical_and_semantic_checks
7. route_human_review
8. publish_candidate_or_approved_asset

Operations are a logical contract sequence, not a mandate to create a new runtime or engine. Existing owner systems may implement them through adapters. Each operation records input IDs/versions, output IDs/digests, actor/tool identity, timestamp, result and failure reason. Retry must be idempotent for the same operation ID and identical input digest set.

## 5. Invariants

1. Generation output is a candidate, never automatically canon.
2. Every byte-changing edit creates a new asset digest and generation/edit record; prior assets remain immutable.
3. A local edit triggers revalidation of all affected constraints, not just edited region.
4. I74 and I75 are separate gates; a high aggregate score cannot compensate for critical identity/style failure.
5. Model/provider availability does not establish licensing, provenance or fitness.

Common invariants:
- UNKNOWN is not PASS; BLOCKED is not success; a score is not proof.
- Machine validation and human approval are separate evidence types.
- Approval is never inferred from file existence, CI success, a status label or a generated artifact.
- No downstream cycle may mutate an upstream source-of-truth artifact.
- Every accepted artifact binds exact source versions and SHA-256 digests of evaluated bytes.
- All timestamps are UTC; media timing uses explicit integer frames/ticks and a declared timebase.

## 6. Validation and acceptance

1. Output is decodable and matches declared media type/dimensions/profile.
2. SHA-256 matches exact stored bytes; generation record binds inputs and outputs.
3. All applicable I74/I75 critical checks pass; unsupported checks remain UNKNOWN and block approval.
4. Rights/policy status is verified or asset is blocked from production use.
5. Human reviewer approves exact digest and pinned constraint versions.

Verdicts are PASS, FAIL, UNKNOWN or BLOCKED. PASS requires all mandatory machine checks and required human approvals. FAIL records a violated invariant. UNKNOWN means evidence is insufficient. BLOCKED means a prerequisite, authority or required approval is missing. A partial score MUST NOT promote UNKNOWN/BLOCKED to PASS.

## 7. Interfaces and dependencies

- C16 -> C17: approved visual assets feed the versioned visual bible; candidates remain excluded.
- C16 consumes C12, C13, I74 and I75 as version-pinned constraints.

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
