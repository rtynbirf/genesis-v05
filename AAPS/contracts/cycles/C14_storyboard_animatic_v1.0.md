# C14 — Storyboard & Animatic Contract v1.0

**Contract ID:** AAPS-C14-CONTRACT  
**Version:** 1.0.0  
**Contract status:** CANONICAL_AUTHORED_BASELINE / PRODUCTION_GATED  
**Historical status:** retained separately in the recovery dossier; this document does not rewrite it  
**Authority:** AAPS canonical design baseline under the owner's explicit delegation dated 2026-12-18; newly authored, not a recovered historical original  
**Effective use:** canonical for AAPS architecture and design from 2026-12-18; production execution remains gated by implementation conformance and project-specific approval.

## 1. Purpose and boundary

Организует повествование в последовательность шотов и временную структуру; обеспечивает воспроизводимую проверку ритма, непрерывности и длительности до production animation.

This contract defines the AAPS design baseline for C14. It is newly authored because the original complete specification was not located in the inspected source set. It MUST NOT be cited as evidence that an earlier original C14 document existed. The historical recovery dossier and status record remain unchanged.

## 2. Inputs

1. Narrative/Editorial Brief — required: beats, dialogue/audio cues, target duration and story order.
2. C12 Composition Blueprints — required per governed shot; pinned versions.
3. C13 Camera Packages — required per governed shot; pinned versions.
4. Audio Timing Reference — optional; required for locked dialogue/music synchronization with explicit timebase.

Every input is an immutable reference to an identified artifact version. Missing required input is BLOCKED, never silently defaulted. An optional input may be omitted only when its omission does not invalidate a declared constraint.

## 3. Outputs

1. Storyboard Package — ordered shot list, panels, action, dialogue/audio cues, transitions and continuity notes.
2. Animatic Package — shot timing, frame/timebase, audio alignment and preview references.
3. Editorial Validation Report — coverage, continuity, timing and unresolved gaps.
4. Revision Impact Record — timing/order/shot change impact.

Outputs are immutable, content-addressed artifacts. Revisions create a new version and preserve the prior artifact and review history.

## 4. Operations

1. ingest_story_beats
2. build_shot_coverage
3. assign_shot_ids
4. attach_composition_and_camera
5. author_panels_and_action
6. establish_timebase_and_timing
7. align_audio_cues
8. validate_continuity_and_duration
9. publish_storyboard_and_animatic

Operations are a logical contract sequence, not a mandate to create a new runtime or engine. Existing owner systems may implement them through adapters. Each operation records input IDs/versions, output IDs/digests, actor/tool identity, timestamp, result and failure reason. Retry must be idempotent for the same operation ID and identical input digest set.

## 5. Invariants

1. Stable shot_id persists across storyboard, animatic, layout and edit; superseded shots remain traceable.
2. Time is integer frames at an explicit rational frame rate OR integer ticks at a declared timebase; floating-point seconds are not source of truth.
3. All shot durations are positive; transitions and overlaps are explicit.
4. No silent removal of a story beat, dialogue cue or approved shot.
5. A timing edit invalidates all derived time-aligned artifacts.

Common invariants:
- UNKNOWN is not PASS; BLOCKED is not success; a score is not proof.
- Machine validation and human approval are separate evidence types.
- Approval is never inferred from file existence, CI success, a status label or a generated artifact.
- No downstream cycle may mutate an upstream source-of-truth artifact.
- Every accepted artifact binds exact source versions and SHA-256 digests of evaluated bytes.
- All timestamps are UTC; media timing uses explicit integer frames/ticks and a declared timebase.

## 6. Validation and acceptance

1. Every required narrative beat is covered or explicitly dispositioned.
2. Shot order, IDs, durations, transition overlaps and total runtime reconcile exactly in integer timebase.
3. C12/C13 versions are pinned for each governed shot.
4. Audio cues align within project-declared tolerance; no universal tolerance is assumed.
5. Human director/editor approval is required before animatic lock.

Verdicts are PASS, FAIL, UNKNOWN or BLOCKED. PASS requires all mandatory machine checks and required human approvals. FAIL records a violated invariant. UNKNOWN means evidence is insufficient. BLOCKED means a prerequisite, authority or required approval is missing. A partial score MUST NOT promote UNKNOWN/BLOCKED to PASS.

## 7. Interfaces and dependencies

- C14 -> F28: shot timing, action and camera intent constrain blocking and scene layout.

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
