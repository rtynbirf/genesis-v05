# C17 — Visual Bible & Canon Registry Contract v1.0

**Contract ID:** AAPS-C17-CONTRACT  
**Version:** 1.0.0  
**Contract status:** CANONICAL_AUTHORED_BASELINE / PRODUCTION_GATED  
**Historical status:** retained separately in the recovery dossier; this document does not rewrite it  
**Authority:** AAPS canonical design baseline under the owner's explicit delegation dated 2026-12-18; newly authored, not a recovered historical original  
**Effective use:** canonical for AAPS architecture and design from 2026-12-18; production execution remains gated by implementation conformance and project-specific approval.

## 1. Purpose and boundary

Поддерживает версионируемую human-readable и machine-readable визуальную истину проекта; агрегирует одобренные assets и ссылки на identity/style authorities, не переписывая их.

This contract defines the AAPS design baseline for C17. It is newly authored because the original complete specification was not located in the inspected source set. It MUST NOT be cited as evidence that an earlier original C17 document existed. The historical recovery dossier and status record remain unchanged.

## 2. Inputs

1. Approved Visual Assets from C16 — required for asset entries; exact digest and approval event.
2. I74 Character Identity Packages — required for character canon references; pinned versions.
3. I75 Style Identity Packages — required for style canon references; pinned versions.
4. Project Visual Governance — required: authority roles, lifecycle policy, locale and release scope.

Every input is an immutable reference to an identified artifact version. Missing required input is BLOCKED, never silently defaulted. An optional input may be omitted only when its omission does not invalidate a declared constraint.

## 3. Outputs

1. Visual Bible Human Layer — readable rules, references, examples and exclusions.
2. Visual Bible Machine Layer — typed references, IDs, versions, digests, lifecycle state and provenance.
3. Visual Bible Release Manifest — immutable versioned snapshot and change log.
4. Conflict Report — required whenever upstream authorities or asset records disagree.

Outputs are immutable, content-addressed artifacts. Revisions create a new version and preserve the prior artifact and review history.

## 4. Operations

1. collect_approved_assets
2. resolve_identity_and_style_refs
3. normalize_visual_entries
4. classify_lifecycle_state
5. detect_conflicts_and_supersession
6. render_human_and_machine_layers
7. validate_release_manifest
8. publish_bible_release

Operations are a logical contract sequence, not a mandate to create a new runtime or engine. Existing owner systems may implement them through adapters. Each operation records input IDs/versions, output IDs/digests, actor/tool identity, timestamp, result and failure reason. Retry must be idempotent for the same operation ID and identical input digest set.

## 5. Invariants

1. Lifecycle states are REFERENCE, CANDIDATE, APPROVED, DEPRECATED, REJECTED; transition events are explicit and append-only.
2. Only exact-digest C16 assets with accepted review events can enter APPROVED.
3. C17 references I74/I75; it cannot edit, override or silently recalibrate them.
4. Supersession never deletes old releases; a release manifest is immutable.
5. Conflicts are represented, not resolved by recency or aggregate scores.

Common invariants:
- UNKNOWN is not PASS; BLOCKED is not success; a score is not proof.
- Machine validation and human approval are separate evidence types.
- Approval is never inferred from file existence, CI success, a status label or a generated artifact.
- No downstream cycle may mutate an upstream source-of-truth artifact.
- Every accepted artifact binds exact source versions and SHA-256 digests of evaluated bytes.
- All timestamps are UTC; media timing uses explicit integer frames/ticks and a declared timebase.

## 6. Validation and acceptance

1. Human and machine layers are generated from the same versioned source data.
2. Every entry resolves to an asset or package ID, version, digest and authority.
3. Lifecycle transitions are allowed by the transition table and have actor/time/reason evidence.
4. No APPROVED entry lacks exact C16 approval evidence.
5. Human curator/visual director signs the exact release manifest.

Verdicts are PASS, FAIL, UNKNOWN or BLOCKED. PASS requires all mandatory machine checks and required human approvals. FAIL records a violated invariant. UNKNOWN means evidence is insufficient. BLOCKED means a prerequisite, authority or required approval is missing. A partial score MUST NOT promote UNKNOWN/BLOCKED to PASS.

## 7. Interfaces and dependencies

- C17 -> F28: layout uses released visual canon as reference constraints; no reverse mutation.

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
