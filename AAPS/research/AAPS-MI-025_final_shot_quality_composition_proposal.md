# AAPS-MI-025 — Final Shot Quality Evaluation: capability composition proposal

**Date:** 2026-12-18  
**Status:** PROPOSED / READ-ONLY DESIGN  
**Working label in conversation:** “F39 — Final Shot QC”  
**Registry authority:** none. “F39” is not asserted as a canonical Master Cycle Registry ID.  
**Execution authority:** none. This proposal does not run production, approve a shot, or release an episode.

## 1. Why this proposal exists

The production conversation has used “F39 — Final Shot QC” as a convenient name for the final shot-review activity. The current AAPS baseline does not authorize promoting that label into a new production cycle: the Master Cycle Registry reconstruction is explicitly non-canonical, and the AAPS architecture requires evidence-based registry reconciliation before new cycle IDs or execution authority are introduced.

The actual need is valid: compose the checks required to decide whether a particular shot is ready for its intended downstream use. The proposal therefore defines a **capability composition**, not a new independent QC engine or a mandatory last stage in a linear pipeline.

## 2. Architectural fit

AAPS Emergent Production Fabric generates a temporary, inspectable work graph from the shot's intended use, current artifact state, constraints, available capabilities, evidence and resources. Shot review may be initiated:
- before rendering, to detect upstream defects cheaply;
- after a render, to evaluate image/audio/motion evidence;
- after compositing, to inspect the assembled shot;
- at sequence or episode level, to evaluate continuity and delivery readiness;
- after a change, to re-run only checks affected by the change.

The route may branch, parallelize, merge, loop or stop. No fixed F28→F29→…→F39 chain is created by this proposal.

## 3. Reuse-first ownership map

| Concern | Existing owner / evidence source | AAPS role |
|---|---|---|
| Project-specific acceptance and production gates | GENESIS G0–G7 and PRODUCTION_GATES_G0_G7.md | Read-only consume; preserve source verdict |
| Artifact integrity and consistency | GENESIS PRODUCTION_VALIDATOR.py and manifests | Invoke through an authorized adapter only after contract review |
| Science and factual correctness | GENESIS science cards / source references | Verify evidence coverage; never replace domain owner |
| Safety | GENESIS safety cards and safety gates | Preserve hard blocks; never average away a safety failure |
| Visual identity / character continuity | Existing character and visual canon owners (I74/I75 are candidate labels pending registry reconciliation) | Gather version-bound evidence; do not create duplicate canon |
| Motion / acting quality | Existing motion, rig, acting and scene artifacts; coverage is currently partial/unverified | Discover and reuse verified checks; label gaps UNKNOWN |
| Audio / dialogue quality | Existing audio, dialogue, music and mix owners; coverage is currently partial/unverified | Gather measured and perceptual evidence without inventing a universal score |
| Shot/sequence continuity | Existing continuity owner, if verified for the project | Request local and cross-shot checks; preserve ownership |
| Evidence integrity | POLYMATH OS proven audit / evidence patterns (reuse candidate) | Adapter only after license, schema and runtime review |
| Human decision / signoff | Authorized project reviewer via existing human-intent contract | Bind approval to exact artifact version and reviewer authority |

AAPS aggregates evidence and exposes conflicts. It does not become the source of truth for any donor system.

## 4. Inputs

Each invocation declares only the inputs needed for its intended use. Typical inputs include:
- shot ID and intended downstream use (preview, editorial review, final episode, archive, distribution);
- exact versions/hashes of source scene, layout, camera, animation, facial performance, dialogue, audio, render and composite artifacts that actually exist;
- project acceptance profile and applicable hard constraints;
- character/style/science/safety canon references with provenance;
- upstream source-verifier results and their exact run IDs;
- relevant neighboring shots and continuity evidence;
- output format, color/audio specifications and delivery contract;
- reviewer role/authority requirements.

Missing inputs remain missing. A label, filename, cycle number or completed render is not proof that a dependency was satisfied.

## 5. Output contract

The composition returns a version-bound **Shot Quality Evidence Bundle** containing:
1. artifact identity and hashes;
2. intended-use profile and applicable check plan;
3. source-verifier results with owner, run ID, timestamp and evidence fingerprint;
4. visual, motion, audio, factual, safety, continuity and technical findings where applicable;
5. evidence gaps and unavailable checks;
6. conflicts between source systems;
7. critical defects and their affected frame ranges / assets;
8. remediation suggestions routed to the responsible owner;
9. impact map for any changed input;
10. human review request and decision record, if required;
11. a non-authoritative aggregate readiness view with explicit limitations.

The bundle is evidence, not an approval token.

## 6. Route synthesis algorithm

For each shot, construct a task graph using this sequence:

1. **Resolve intent.** Determine what “ready” means for this specific use. A blocking preview and a final delivery master require different evidence.
2. **Resolve constraints.** Load hard safety, rights, identity, technical and project constraints. Separate them from preferences and quality trade-offs.
3. **Fingerprint inputs.** Record immutable artifact versions, hashes, owners and provenance.
4. **Discover capabilities.** Query existing validators, render inspectors, media probes, continuity tools and authorized reviewers. Do not instantiate a duplicate capability where an owner already exists.
5. **Select checks by risk and use.** Choose required checks, optional checks, sampling depth and human review based on impact, uncertainty and downstream exposure.
6. **Build alternative routes.** Compare feasible plans for coverage, cost, latency, reproducibility, risk and reversibility. Preserve viable alternatives.
7. **Execute read-only checks first.** Run independent technical and source-owned validators in parallel where safe. Do not mutate source artifacts.
8. **Run perceptual checks.** Inspect representative frames, motion intervals, audio segments and cross-modal synchronization. Sampling must be declared; sampled inspection cannot claim exhaustive coverage.
9. **Reconcile evidence.** Normalize status vocabulary while retaining each source's original verdict and semantics. Never promote UNKNOWN, NOT_RUN, SKIPPED, UNAVAILABLE or INCONCLUSIVE to PASS.
10. **Resolve conflicts.** Route conflicts to the artifact owner or authorized human. Do not silently choose the most favorable result.
11. **Assess impact.** If an input changes, invalidate only dependent checks using explicit provenance edges; rerun only the affected subgraph.
12. **Produce decision support.** Return findings, blockers, residual uncertainty and the exact evidence needed for the next decision.
13. **Record learning.** Compare predicted effort/defect detection with observed outcomes. Propose versioned improvements; do not silently change acceptance policy.

## 7. Status semantics

| Status | Meaning |
|---|---|
| PASS | The named check ran on the exact artifact version and its declared criteria passed |
| FAIL | The named check ran and found a criterion violation |
| UNKNOWN | Evidence is insufficient to determine the result |
| NOT_RUN | The check has not been executed |
| BLOCKED | The check cannot run because a prerequisite or authority is missing |
| UNAVAILABLE | The required capability or environment is unavailable |
| INCONCLUSIVE | The check ran but did not support a reliable conclusion |
| NOT_APPLICABLE | The check does not apply to this intended use, with a recorded reason |

The aggregate view is not a weighted average. A critical safety, rights, factual, identity or technical blocker remains visible regardless of other scores. A high average cannot compensate for a critical failure.

## 8. Evidence record

Every check result should retain, where available:
- check ID and check-definition version;
- source owner and verifier identity;
- artifact ID, version and SHA-256;
- tool/model/version and configuration;
- execution timestamp and environment;
- sample/frame/time ranges inspected;
- raw result and normalized status;
- thresholds and measurements;
- evidence locator(s);
- reviewer identity and authority, if human;
- limitations, uncertainty and known blind spots.

No evidence locator means the corresponding claim remains unverified.

## 9. Human review and authority

Human review is selected by risk, not inserted as a ceremonial final button. It is mandatory when:
- the project contract requires signoff;
- evidence conflicts or remains inconclusive on a critical matter;
- subjective acting, emotion, humor, cultural interpretation or audience comprehension is material;
- a proposed repair changes story intent, character identity, style canon or approved creative direction;
- the decision is irreversible or has external release consequences.

An approval must identify the exact artifact hash, reviewer, authority, scope, timestamp and evidence bundle. Approval of one version does not approve a later version.

## 10. Failure handling and recovery

- Technical failure: preserve logs, classify environment/tool/input failure, retry only under an idempotent and bounded policy.
- Defect found: route to the artifact owner; retain defect evidence and affected ranges.
- Missing capability: return UNAVAILABLE or UNKNOWN and create a capability-gap proposal, not a fabricated PASS.
- Conflicting canon: preserve both sources and escalate to the canon owner.
- Changed input: invalidate dependent evidence by provenance graph and re-run only the affected subgraph.
- Lost or corrupted evidence: fail closed for claims that depend on it.
- Reviewer unavailable: remain BLOCKED/PENDING; do not infer consent.

## 11. Acceptance of this proposal

This proposal itself is accepted for further design only when:
- existing GENESIS validators and project gates are mapped to exact interfaces;
- visual, motion, audio and continuity owners are identified or explicitly marked UNKNOWN;
- the status-normalization contract preserves source semantics;
- no donor system is mutated;
- a read-only pilot can produce a reproducible evidence bundle on one known shot;
- failure, missing evidence and source-conflict cases are tested;
- human signoff is version-bound and cannot be inferred from technical PASS.

No production approval is granted by passing these design checks.

## 12. Bounded pilot

Suggested pilot: one existing EP002 shot with a known render/scene lineage and source-owned gate evidence. The pilot must:
- fingerprint the exact shot artifacts;
- consume GENESIS gate/validator outputs read-only;
- inspect visual, motion and audio evidence only where real artifacts and capabilities exist;
- preserve missing motion/perceptual checks as UNKNOWN or NOT_RUN;
- create a report with frame/time ranges and evidence locators;
- demonstrate that changing one input invalidates only dependent checks;
- leave all GENESIS files, manifests, gates and approvals unchanged.

The pilot is not a claim that the current EP002 animatic has live character animation.

## 13. Open questions / unresolved dependencies

- Canonical MCR entry and identifier for this capability: UNKNOWN.
- Exact owner and contract for motion perceptual QA: PARTIAL / UNKNOWN.
- Exact owner and contract for visual identity regression: PARTIAL / UNKNOWN.
- Exact owner and contract for audio perceptual QA: PARTIAL / UNKNOWN.
- Cross-shot continuity contract and authority: requires owner verification.
- License/runtime suitability of donor evidence tooling: NOT REVIEWED.
- Whether this composition belongs inside an existing quality/production capability or warrants a new registry entry: unresolved until MCR reconciliation.

## 14. Decision requested

Review this as a capability-composition proposal. If accepted, the next work is a read-only pilot and contract tests. Only after the pilot, source-owner confirmation and MCR reconciliation may the registry owner decide whether to assign a canonical cycle ID. Until then, “F39” remains a conversation label, not a system fact.
