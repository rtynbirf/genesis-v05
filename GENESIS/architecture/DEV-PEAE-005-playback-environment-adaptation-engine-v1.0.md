# GENESIS — Playback Environment Adaptation Engine (PEAE) v1.0

- Source: ПРОИЗВОДСТВО.txt, Part I / Stage 1 / Item 5: "Определение предполагаемой платформы просмотра."
- Stable ID: DEV-PEAE-005
- Status: DESIGNED + IMPLEMENTED; CI verification pending
- Branch: docs/aaps-mi-016-production-critique-20261218

## 1. Scope and boundary
Select and describe intended playback environments and derive production, experience, accessibility and validation constraints from them. A platform is the playback environment/device/player ecosystem, not the distribution format. Item 6 owns distribution channels and release format. Do not silently decide genre, runtime, aspect ratio, codec, resolution or delivery package: derive technical candidates later and route approvals to their owning decisions.

## 2. Research synthesis and adopted principles
- W3C Web Media Application Developer Guidelines: define target devices and user experience, then create rendition sets; players select variants based on bandwidth, codec, resolution and device capability. Its examples are not universal prescriptions.
- Apple HLS and MPEG-DASH: adaptive streaming supports multiple representations and client selection under changing network conditions. CMAF can support interoperable segmented media packaging across HLS/DASH ecosystems.
- IETF RFC 9317: adaptive bitrate selection balances quality, throughput, buffer health and device capability; no single bitrate ladder is optimal for every population.
- ITU-R BT.2408: HDR/SDR monitoring and mapping require deliberate color-volume and display-capability management; an HDR master viewed on an SDR screen cannot be judged by casual appearance alone.
- W3C WAI media accessibility: captions, transcripts and audio description support different access needs; accessibility must be considered in design, not patched at the end.
Adopt: test actual device/player classes; design for graceful degradation; preserve artistic intent across displays; never assume a platform label fully describes a viewer's screen, network, audio setup or accessibility needs; separate platform from distribution.

## 3. Playback environment profile
Each target environment records:
- environment_id, class (CINEMA / TV / DESKTOP / LAPTOP / TABLET / PHONE / WEB_PLAYER / STREAMING_DEVICE / VR_XR / SPECIALIZED / UNKNOWN)
- importance (PRIMARY / SECONDARY / OPTIONAL), rationale and approval
- display traits: screen size class, viewing distance/context, orientation, aspect constraints, resolution/HDR/color capabilities (known / variable / unknown)
- playback traits: player ecosystem, codec/container support (known / variable / unknown), frame-rate handling, buffering/ABR behavior
- network assumptions (offline / constrained / broadband / variable / unknown)
- audio traits (stereo / multichannel / headphones / speaker / unknown; do not infer)
- interaction traits (passive / touch / pointer / controller / head-tracked / unknown)
- accessibility requirements: captions, subtitle safe areas, transcripts, audio description, reduced-motion considerations, localization
- user context: shared/private, ambient light, interruptions, co-viewing, unknown
- evidence_refs, confidence, hypotheses, limitations, test matrix and review date

## 4. Engine algorithm
1. Load approved purpose, audience and age-calibration packages.
2. Collect explicitly requested playback environments; never infer a platform from distribution format.
3. Distinguish primary, secondary and optional environments with rationale.
4. For each, profile screen, orientation, viewing distance, player, codec, frame-rate, HDR/SDR, network, audio, interaction and accessibility capabilities; mark unknowns.
5. Derive creative risks: text legibility, visual detail, action readability, safe framing, color/contrast, audio intelligibility, pacing, captions and audio-description conflicts.
6. Derive technical candidate requirements, but leave final master/rendition/codec decisions to technical specification and delivery stages.
7. Design device/player test matrix covering representative and boundary cases, including low bandwidth and SDR fallback where relevant.
8. Check artistic-intent preservation and graceful degradation; do not create platform-specific crops or edits without explicit creative approval.
9. Record facts vs sourced constraints vs hypotheses vs unknowns.
10. Human approves the target environment set and priority.
11. Re-test on representative physical devices and players at animatic, picture lock and final encode.
12. Version every change; perform impact analysis when environment targets change.

## 5. Acceptance criteria
- Platform/playback environment is explicitly distinguished from distribution format.
- At least one primary environment is approved, or status remains NEEDS_DECISION.
- Unknown capabilities are not invented.
- Primary/secondary/optional priorities and rationale are recorded.
- Accessibility requirements and playback contexts are considered.
- Creative and technical risks are mapped to testable checks.
- Technical specs are candidates, not silently finalized here.
- Representative physical-device/player testing is specified.
- HDR/SDR and variable network behavior are addressed when applicable.
- Human approval and version history are mandatory.

## 6. Outputs
- Playback Environment Register
- Primary/Secondary Environment Decision
- Device & Player Capability Matrix
- Creative Impact / Risk Matrix
- Accessibility Playback Requirements
- Technical Candidate Constraints
- Device/Player Test Matrix
- Approval and Change-Impact Record

## 7. GENESIS integration
Inputs: DEV-PPIE-002 Purpose Charter, DEV-ACIE-003 Audience Context Package, DEV-DACE-004 Age Calibration Package, project brief.
Outputs: approved playback environment profile and test matrix.
Interfaces: item 6 distribution format; item 14 technical characteristics; item 15 production method; later layout, UI/title-safe, sound mix, color pipeline, encoding, QC and release.
Gate: no platform-dependent framing, typography, sound or encode decisions become final before target environments are approved.
Failure: platform/distribution conflation, unknown capabilities treated as facts, missing accessibility plan or absent primary environment -> NEEDS_HUMAN_REVIEW / NEEDS_DECISION.

## 8. GENESIS application — provisional
Project context indicates child-oriented educational/entertainment animation, but the target playback platform has not been explicitly approved. Do not assume YouTube, television, phone or tablet. Record candidates only after project decision and test evidence. Item 6 remains separate.

## 9. Status
Deterministic playback-environment profile validator and unit tests implemented. GitHub CI and physical-device tests pending. No claim of platform certification or release readiness.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and exchanges transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer authority, infer fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
