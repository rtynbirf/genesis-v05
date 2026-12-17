# AAPS-MI-009 — Artifact Ownership & Interface Contract Mapping

**Date:** 2026-12-17  
**Status:** SOURCE-VERIFIED SCOPED BASELINE / OWNERSHIP AND AAPS CYCLE MAPPINGS PARTLY UNKNOWN  
**Repository:** `rtynbirf/genesis-v05`

## 1. Purpose

Move from a dependency graph to a traceable map of the actual objects exchanged by the production ecosystem: artifact identity, custodian, producer, consumers, version, authority, acceptance, provenance and mutation boundary.

This wave deliberately starts with the existing GENESIS `apo-chemu` pilot, not a fictional account-wide registry.

## 2. Source evidence inspected

| Artifact | Blob SHA | What it establishes |
|---|---|---|
| `PILOT_001_RELEASE_MANIFEST.json` | `e43fea59e1a45756a0fcf4516624643f96eee0e5` | Episode build inputs, deliverables, versions, technical status, approvals, provenance and release block |
| `VISUAL_BIBLE.md` | `247685fac03d3f4980ec4ed1bfa472f5fe5ee5ea` | Visual authority hierarchy, asset metadata requirements, lifecycle gates and open visual-direction state |
| `PRODUCTION_PIPELINE.json` | `6dde1ad9ed1020e8a4b739859092e610586bef7a` | Project gate states, evidence references, reported attribution and separate signoff field |
| `PILOT_002_RELEASE_MANIFEST.json` | `0896b8c2267a8abbda0513380df6aa1feca77bf9` | Draft episode contract with continuity, science lock, approvals and not-created deliverables |

The corresponding artifact paths were checked against the repository tree. The release builder script discrepancy below was found during this check.

## 3. Ownership model

Do not collapse these roles:
- **Domain owner/custodian:** system responsible for the artifact's lifecycle. In this pilot, GENESIS/apo-chemu.
- **Producer:** process or tool that creates a version.
- **Consumer:** downstream process that reads or transforms it.
- **Approver:** person/authority that accepts the artifact for a defined use.
- **Transport:** mechanism that moves bytes or references; it does not own meaning.
- **AAPS integration owner:** AAPS owns the cross-project mapping and adapter contract, not the source project's artifact or approval.

The machine-readable catalog records these separately. Where the source does not identify a person, exact role or canonical AAPS cycle, the value remains UNKNOWN.

## 4. Verified artifact chain: GEN-APO-001

`Screenplay + storyboard shotlist + audio cue sheet + science/safety review`

`→ animatic (G5 source; timing truth)`

`→ final mix + stems + captions + 16:9 master`

`→ 9:16 shorts`

`→ release manifest + human acceptance`

This is the chain evidenced by the release manifest. It is not proof that every item has passed final human review.

### Technical build vs acceptance

The release manifest reports the mix, stems, captions, master and shorts as `built_technical`. It also explicitly records science, safety, education, direction, animation, audio-rights and platform acceptance as pending, and states release is blocked until required approvals are complete. The pipeline has G6 BLOCKED and G7 NOT_STARTED for apo-chemu-001.

Therefore:
- built ≠ approved;
- manifest presence ≠ verified bytes;
- GENESIS PASS ≠ human signoff;
- AAPS observation ≠ permission to mutate or release.

## 5. Visual Bible authority and asset contract

The current Visual Bible says its visual direction is OPEN pending reference collection and representative style test. It defines an authority order: approved, versioned project assets and signed-off decisions outrank the Visual Bible; the Visual Bible/Character Bible outrank episode boards and art briefs; prompts and drafts are lowest. Lower-level assets must not silently override higher-level references.

Its required asset record fields include stable ID, version, author, source/reference, rights/licence, creation date, approval state, approver, intended use and superseded version. The MI-009 catalog adopts these fields as a minimum, adding producer/consumer and provenance links.

## 6. Important discrepancy found

The episode 001 release manifest declares the builder as `scripts/gen_ep001_final.py` but does not state the path base. The repository tree confirms the file exists at repository-root `scripts/gen_ep001_final.py`, not at `GENESIS/production/apo-chemu/scripts/gen_ep001_final.py`.

This is a path-base ambiguity, not proof of a broken build: the path resolves if interpreted as repository-root-relative. The manifest should explicitly declare that convention or its working directory. Do not claim reproducible build until a clean-checkout build proves the path and inputs.

## 7. SINGULYAR reuse decision

Reuse the architectural pattern from SINGULYAR ·30 / Contracts V1: typed object manifest, integrity, explicit accept/reject, append-only evidence and strict separation of meaning from transport. Reuse ·19/·21/·22/·53 only for human identity/consent, accessible representation and honest handoff states where applicable.

Do not import karaoke-domain intents or treat the whole SINGULYAR application as an AAPS artifact service. No SINGULYAR runtime/code integration is approved by this mapping.

## 8. Machine-readable deliverable

`AAPS/contracts/artifact_ownership_interface_map.v0.1.0.json`

Includes scoped artifact records, source blob SHAs, role distinctions, acceptance boundaries, unresolved cycle mappings, and the build-path discrepancy.

## 9. Acceptance criteria

- [x] Inspect actual GENESIS release manifest, Visual Bible and pipeline.
- [x] Identify a real producer/consumer chain from declared manifest references.
- [x] Separate custodian, producer, consumer, approver and transport.
- [x] Record human acceptance independently from technical build.
- [x] Preserve UNKNOWN AAPS cycle mappings.
- [x] Detect and record a reproducible-build path discrepancy.
- [ ] Recover canonical AAPS cycle input/output schemas.
- [ ] Verify file hashes and rights metadata for every artifact.
- [ ] Reconcile builder working-directory semantics in a clean checkout.
- [ ] Define and test a versioned cross-system artifact exchange envelope.

## 10. Decision

MI-009 creates a scoped, evidence-backed artifact ownership baseline. It does not change GENESIS artifacts, production gates, approvals, or release state. AAPS may observe and map these artifacts read-only. Write operations require separate, explicit, artifact-scoped authorization.
