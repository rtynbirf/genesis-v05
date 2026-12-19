# GENESIS — Distribution Strategy & Release Orchestration Engine (DSROE) v1.0

- Source: ПРОИЗВОДСТВО.txt, Part I / Stage 1 / Item 6: "Определение формата распространения: кинотеатр, телевидение, YouTube, стриминговая платформа, социальные сети."
- ID: DEV-DSROE-006
- Status: Designed; implementation and CI verification tracked separately.

## Scope and boundaries
Choose how the work is licensed, packaged, delivered, released, localized, maintained and measured. Do not conflate:
- Item 5: playback environment/device/player.
- Item 6: distribution channel and release/business model.
- Item 14 and delivery stages: technical master/rendition specifications.

Candidate channel classes: cinema, broadcast TV, SVOD, AVOD, TVOD, video platforms, social networks, festivals, educational/institutional licensing, direct distribution, physical media and other justified routes. Examples in the source list are not exhaustive or mandatory.

## Research-derived design constraints
- Netflix Partner Knowledge Hub lists distinct delivery families (IMF, audio mastering/archive, M&E, VFX, DCP, screening/review) and warns that applicability varies by title and its Delivery Requirements List. No universal Netflix package is assumed.
- SMPTE's Digital Cinema overview describes DCP as a packaged file-based composition governed by standards for packaging, operations, security and quality. Cinema delivery therefore needs a dedicated theatrical package and validation path.
- EBU R 128 v5 recommends -23 LUFS programme loudness for broadcast workflows, with separate supplements for streaming and cinematic content. This is not a universal target for every platform or creative master.
- YouTube requires disclosure for specified realistic AI-generated/altered content (e.g. realistic people/events/places); this does not mean every obviously fantastical animated cartoon automatically triggers the same disclosure. Check current policy at upload.
- Platform requirements change: record official source, date/version checked and reviewer; re-check at delivery and release.
- Colleague critique integrated: chain-of-title and contracts before exploitation; child-directed compliance; AI provenance/disclosure; per-channel versions; localization/accessibility; delivery receipts/rejections; release monitoring, correction and archive.

## Channel profile
Each channel stores: stable ID/type; territory/language/audience; priority; exclusivity and release window; business model; rationale and owner; delivery profile reference; metadata/artwork/credits/age classification; localization and accessibility deliverables; rights and consent matrix (underlying IP, script, artwork, music, voice/performance, third-party assets, AI tool terms; territory, term, media, exclusivity, sublicensing, promotional and derivative rights); child-directed/privacy/advertising review; AI provenance and disclosure decision; dated platform policy evidence; secure delivery/checksum/receipt/ingest status; rejection/resubmission lineage; release schedule/timezone/embargo; live verification; monitoring/analytics; takedown/correction plan; archival obligations.

## Algorithm
1. Load approved purpose, audience, age and playback profiles.
2. Generate candidate channel routes without assuming any one platform.
3. Compare audience fit, creative fit, reach, economics, rights feasibility, localization burden, compliance risk, operations cost and reversibility; keep dimensions visible, not an opaque score.
4. Select primary, secondary, experimental and excluded routes with rationale.
5. Capture current official delivery/policy requirements, source URL and checked date for each selected route.
6. Clear chain-of-title and consents before licensing, upload or public exploitation; unresolved rights block release.
7. Reference approved technical masters and create per-channel delivery manifests; channel choice cannot silently change the master specification.
8. Prepare localization, captions/SDH, transcripts, audio description, metadata, credits and artwork as applicable.
9. Review child-directed settings, advertising/privacy and regional obligations; escalate legal uncertainty.
10. Evaluate AI provenance/disclosure against destination-specific current rules.
11. Run package QC: integrity/checksum, duration, frame rate, audio, color, captions, language, metadata, artwork, credits, rights and playback.
12. Deliver securely; record receipt, ingest acceptance, rejection and resubmission lineage.
13. Publish only after gates pass; verify live listing, playback, language tracks, captions, artwork, age settings and territorial availability.
14. Monitor availability, errors, feedback, policy changes, rights expiry and takedown triggers.
15. Correct/withdraw with version lineage and incident record; preserve approved master and release evidence.
16. Human approval is mandatory for channel strategy, rights, compliance and publication.

## Acceptance gate
Exactly one primary route or NEEDS_DECISION; item 5 kept separate; territory/window/business model/owner recorded; current policy evidence; rights cleared; child and jurisdictional compliance decided; AI disclosure evidenced; deliverables enumerated; QC and secure receipt captured; live verification, takedown, monitoring and archive owners assigned; human release approval recorded.

## Outputs
Distribution Strategy Charter; Channel Portfolio & Windowing Matrix; Rights/Chain-of-Title Matrix; Policy & Delivery Register; Per-Channel Delivery Manifest; Localization/Accessibility Manifest; Child-Directed Compliance Decision; AI Provenance/Disclosure Record; Delivery/Ingest Log; Release Verification Report; Monitoring/Correction Plan; Approval & Change Record.

## GENESIS integration
Inputs: purpose, audience, DEV-DACE-004, DEV-PEAE-005 and asset provenance. Outputs: approved channel portfolio, rights/compliance gates, delivery manifests and release plan. Interfaces: item 5, item 7, item 14, rights research, localization, QC, encoding, release, analytics and archive. Missing rights, stale policy, failed package QC or absent human approval => BLOCKED / NEEDS_HUMAN_REVIEW.

## Project application
GENESIS is child-oriented educational/entertainment animation. No channel has been formally selected. YouTube, TV, streaming, cinema, social and educational licensing remain candidates. Adult co-viewing is a viewing-context assumption, not a distribution decision. Select a primary route only after comparing audience, rights, production capacity, localization and maintenance costs.

## Status
Specification recorded. Actual platform policy review, legal clearance, test deliveries, CI and live publication remain pending. No claim of platform acceptance or legal clearance.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and supplies/consumes transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer this engine's authority to ENA, silently infer its fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
