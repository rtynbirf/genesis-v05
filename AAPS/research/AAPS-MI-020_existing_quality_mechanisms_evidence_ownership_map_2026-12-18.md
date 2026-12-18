# AAPS-MI-020 — Existing Quality Mechanisms: Evidence & Ownership Map

**Date:** 2026-12-18  
**Status:** SOURCE-VERIFIED INVENTORY / NO NEW QA ENGINE  
**Branch:** `aaps/source-search-reconciled-current-main-2026-12-17`  
**Scope:** AAPS tree + GENESIS `apo-chemu` production source artifacts in the same repository.

## 1. Decision

Do not create a standalone AAPS Quality Intelligence engine. The inspected GENESIS production system already contains a layered quality mechanism with:
- explicit production gates G0–G7;
- a general production validator with named checks V01–V10;
- evidence-bearing validator reports;
- separate visual and audio QC reports;
- release manifests, asset checksums/provenance and issue/decision records;
- independent human sign-off separated from technical PASS.

AAPS should consume and normalize these existing results through read-only adapters and a coverage view. Domain criteria remain owned by GENESIS and the relevant production cycle. This is a source inventory, not a claim that every mechanism is generic, reusable across projects, or currently passing.

## 2. Directly inspected sources

| Mechanism | Exact source | What the source establishes | AAPS treatment |
|---|---|---|---|
| Production gates | `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md` | Eight sequential gates: science, safety, screenplay, direction, sound, animatic, final master, release. Each has inputs, checklist, output and PASS rule. Explicitly states PASS is not human sign-off. | Reuse as project-owned gate evidence; map, do not redefine. |
| General validator | `GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py` | stdlib validator for required artifacts, science evidence/scope, screenplay structure and must-not-say, JSON/card consistency, honest acceptance state, roadmap arithmetic, wardrobe continuity, decision log and gate coverage. | Adapter can expose check IDs/verdicts/details; validator remains owner. |
| Validator report | `GENESIS/production/apo-chemu/VALIDATOR_REPORT_2026-12-17.txt` | Recorded snapshot reports 12 PASS, 0 FAIL, 0 WARN and explicitly says release readiness is NO. It is a dated report, not a fresh execution in this audit. | Preserve run date and report provenance; never infer current state from old report. |
| Visual QC | `GENESIS/production/apo-chemu/assets/release/ep001/qc/agent_visual_qc.md` | Independent visual/build QC; ffprobe, extracted frames, independent visual inspection, master/derivative checks and SHA-256. v2 records prior five FAILs and a focused recheck of changed outputs. | Reuse as visual-QC evidence; retain inspector identity, scope, sample coverage and revision lineage. |
| Audio QC | `GENESIS/production/apo-chemu/assets/release/ep001/qc/agent_sound_qc.md` | Independent instrumental audio QC using ffmpeg/ffprobe/Python; duration, loudness, stems, dialogue/music/effects, subtitle timing and cue-to-take alignment. Records 14 PASS / 0 FAIL and non-blocking observations. | Reuse as audio-QC evidence; preserve metrics, methods, tolerances and caveats. |
| Release gate contract | `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md` G7 | Release requires version, Source Registry, asset rights/provenance, checksums and all acceptance evidence; G6 must close first. | AAPS observes release eligibility; GENESIS owns release. |
| AAPS ownership map | `AAPS/contracts/artifact_ownership_interface_map.v0.1.0.json` | Declares GENESIS as owner of project artifacts, gate state and release manifest; AAPS owns cross-project mapping; external donors own their lifecycle. | Keep this boundary; add quality records only as mapped references. |

## 3. Coverage by quality domain

| Domain | Existing evidence | Coverage assessment |
|---|---|---|
| Scientific correctness / evidence | G0, science cards, validator V02/V04 | Implemented in project-specific form; not a universal factuality engine. |
| Safety | G1 safety card and gate checklist | Explicit gate exists; automated depth is not established by this source audit. |
| Narrative / screenplay | G2, validator V03 | Structural and must-not-say checks exist; artistic quality remains human/editorial. |
| Visual identity / continuity | G3, character/visual bible, wardrobe checks, independent visual QC | Multiple controls exist; not a general character-embedding or motion-consistency model. |
| Audio | G4, independent sound QC and quantitative measurements | Strong measurable coverage for inspected EP001 artifacts; no evidence here of a universal speech/music quality model. |
| Animatic / timing | G5 and timing artifacts | Full-run review and issue logging are required; do not silently repair. |
| Technical export / media | G6, ffprobe and release QC reports | Format, dimensions, FPS, duration and derivative checks are evidenced. |
| Provenance / rights / integrity | G7, release manifest, Source Registry, SHA-256 records | Release-level evidence is required; exact completeness varies by episode/version. |
| Regression / change impact | Repeated QC after revisions and issue log | Revision-specific rechecks exist; a universal automated regression-impact engine is not established. |
| Root cause / autonomous repair | Not established by inspected artifacts | Do not create a repair agent on this evidence. Treat as a candidate gap for further targeted audit. |
| Human approval | Separate `signoff` field and explicit G0–G7 sign-off rule | Existing mechanism; never collapse into technical PASS. |

## 4. Status semantics that must survive integration

1. A technical validator PASS means its declared checks passed for a specific input snapshot.
2. A QC report PASS means the stated scope/method was checked; it does not certify uninspected frames, assets, versions or domains.
3. Human sign-off is a separate decision and must remain separately represented.
4. A previous report is historical evidence. It is not a live health check.
5. Release readiness is an explicit aggregate state; the 2026-12-17 validator report says `НЕТ` despite its 12 PASS / 0 FAIL / 0 WARN.
6. AAPS must preserve the originating system, artifact path, commit/version, report date, check ID, verdict, scope, method and evidence references.

## 5. Reuse plan — adapter, not duplicate engine

Recommended minimal integration surface:

- `QualityEvidenceRef`: immutable source locator + source owner + revision + content hash where available.
- `QualityCheckResult`: check ID, domain, verdict, severity, scope, method, timestamp, producer and evidence refs.
- `HumanAcceptance`: separate actor, decision, rationale, exact artifact/version and timestamp.
- `ReleaseReadinessSnapshot`: derived view with explicit freshness and completeness; never a new authority over GENESIS release state.

The AAPS layer should:
- ingest/read existing reports and manifests;
- normalize statuses without changing source meaning;
- expose missing/stale evidence as UNKNOWN or STALE, never PASS;
- compare report artifact versions with current manifest versions;
- link failed checks to their owning domain and source issue record;
- keep visual, audio, narrative, safety and technical quality dimensions separate;
- avoid mutating source reports, release manifests or production assets.

No new universal QA engine, autonomous repair engine, release authority or parallel approval store is proposed.

## 6. Confirmed gaps and next source checks

Only these gaps are justified by the inspected sources:
- Cross-project portability of GENESIS gate/check contracts is not established.
- Freshness/version binding should be verified for every report against its exact release-manifest artifact hashes.
- Automated regression scope and upstream-to-downstream impact mapping are not established as universal capabilities.
- Root-cause classification and autonomous repair are not established.
- Motion-specific quality (temporal coherence, foot sliding, arcs, deformation, lip-sync) requires a targeted audit of MO-013/CA-019/FE-014 and their actual donor implementations before claiming absence.

Next implementation increment: add a read-only GENESIS quality-evidence adapter that parses existing validator/QC report structures and emits normalized evidence references. Do not execute it against production or write back into GENESIS until a pinned contract and tests exist.

## 7. Limitations

This audit directly reads the listed source files from the AAPS working branch. It does not freshly execute `PRODUCTION_VALIDATOR.py`, re-run ffmpeg/ffprobe, inspect every episode, validate all report hashes, or audit all sibling repositories. The 12/0/0 and 14/0 figures are transcribed as dated source-reported results, not independently reproduced results.

**Conclusion:** GENESIS already owns a meaningful, multi-layered QA system. AAPS should aggregate and trace its evidence, not replace it.
