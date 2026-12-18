# I75 — Style Identity Contract v1.0

**Contract ID:** AAPS-I75-CONTRACT  
**Version:** 1.0.0  
**Contract status:** CANONICAL_AUTHORED_BASELINE / PRODUCTION_GATED  
**Historical status:** retained separately in the recovery dossier; this document does not rewrite it  
**Authority:** AAPS canonical design baseline under the owner's explicit delegation dated 2026-12-18; newly authored, not a recovered historical original  
**Effective use:** canonical for AAPS architecture and design from 2026-12-18; production execution remains gated by implementation conformance and project-specific approval.

## 1. Purpose and boundary

Владеет визуальным языком проекта отдельно от character identity: medium, shape language, line, color, lighting, materials, texture and rendering behavior.

This contract defines the AAPS design baseline for I75. It is newly authored because the original complete specification was not located in the inspected source set. It MUST NOT be cited as evidence that an earlier original I75 document existed. The historical recovery dossier and status record remain unchanged.

## 2. Inputs

1. Style Authority Brief — approved project style references and owner/source provenance.
2. Style Axis Profile — axis IDs, definitions, allowed ranges, criticality and evaluation method.
3. Context Profile — scene, medium, lighting and output constraints.
4. Reference Assets — optional but required for every axis claimed as reference-derived.

Every input is an immutable reference to an identified artifact version. Missing required input is BLOCKED, never silently defaulted. An optional input may be omitted only when its omission does not invalidate a declared constraint.

## 3. Outputs

1. Style Identity Package — immutable version with axes, target values/ranges, critical axes, allowed/forbidden deviations and calibration profile.
2. Style Evaluation Report — per asset: axis-level scores/evidence, critical failures and unknowns.
3. Style Recalibration Proposal — versioned proposal with before/after deltas and impact list.

Outputs are immutable, content-addressed artifacts. Revisions create a new version and preserve the prior artifact and review history.

## 4. Operations

1. register_style_id
2. ingest_style_authority
3. define_style_axes
4. set_targets_and_ranges
5. mark_critical_axes
6. define_contextual_deviations
7. evaluate_candidate_asset
8. propose_recalibration
9. approve_version

Operations are a logical contract sequence, not a mandate to create a new runtime or engine. Existing owner systems may implement them through adapters. Each operation records input IDs/versions, output IDs/digests, actor/tool identity, timestamp, result and failure reason. Retry must be idempotent for the same operation ID and identical input digest set.

## 5. Invariants

1. Style identity is independent from I74; never collapse both into one score.
2. Every axis defines a measurable rubric and evidence source; subjective axes require named human rubric and reviewer.
3. Critical-axis failure blocks approval regardless of aggregate score.
4. Allowed deviations are explicit, context-bounded and versioned.
5. Recalibration creates a new package version and triggers downstream revalidation; no silent drift.

Common invariants:
- UNKNOWN is not PASS; BLOCKED is not success; a score is not proof.
- Machine validation and human approval are separate evidence types.
- Approval is never inferred from file existence, CI success, a status label or a generated artifact.
- No downstream cycle may mutate an upstream source-of-truth artifact.
- Every accepted artifact binds exact source versions and SHA-256 digests of evaluated bytes.
- All timestamps are UTC; media timing uses explicit integer frames/ticks and a declared timebase.

## 6. Validation and acceptance

1. Every critical axis has target, range/rubric, evidence and evaluation method.
2. All critical axes pass; unknown critical axes block approval.
3. Allowed deviations are context-scoped and do not contradict style authority.
4. Package includes forbidden deviations and explicit recalibration/invalidation rules.
5. Style director/authorized reviewer approves exact package version.

Verdicts are PASS, FAIL, UNKNOWN or BLOCKED. PASS requires all mandatory machine checks and required human approvals. FAIL records a violated invariant. UNKNOWN means evidence is insufficient. BLOCKED means a prerequisite, authority or required approval is missing. A partial score MUST NOT promote UNKNOWN/BLOCKED to PASS.

## 7. Interfaces and dependencies

- I75 -> C16: style constraints gate generated assets.
- I75 -> C17: style canon references exact approved package version.
- I75 -> F28: style and staging constraints inform scene layout.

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
