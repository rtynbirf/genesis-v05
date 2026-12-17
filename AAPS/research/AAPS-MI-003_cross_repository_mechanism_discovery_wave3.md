# AAPS-MI-003 — Cross-Repository Mechanism Discovery (Wave 3)

**Date:** 2026-12-17  
**Status:** VERIFIED FILE SNAPSHOT / REUSE CANDIDATES — no integration or production approval.  
**Scope:** Repositories `singulyar`, `polymath-os`, `commons`, `task-graph-propagator`; targeted file-path inspection and full reads of selected files. This is a targeted audit, not a complete source-code or runtime audit of all 91 repositories.

## 1. Important discovery

The earlier assumption that AAPS must recover its registry only from the AAPS project was too narrow. The account contains substantial reusable mechanisms in sibling repositories, especially SINGULYAR.

The strongest directly inspected candidate is:

`rtynbirf/singulyar/БИБЛИОТЕКИ/кристалл/composition.mjs`

Blob SHA: `93060a6bad4834e029cb71f6a3e12272521fd79e`

It is explicitly a composition layer, not a normative core or production runtime. Its header states that the core is untouched, that the machine proposes options rather than deciding, and that new human scenarios should first be composed from existing primitives; a new primitive is introduced only when composition is impossible. It provides:
- a capability/primitive registry;
- declarations of requirements, contributions, representations, transports, permissions and supported intents;
- intent-to-primitive composition;
- capability checking and visible fallback markers;
- explicit human choice and provenance/trace output;
- extension without changing the core.

This is a high-value architectural donor for AAPS's mechanism-first design and composition planning, but its domain is human communication environments. It is not a ready-made animation Composition Blueprint engine. Reuse its pattern, contract semantics and possibly tested code only after domain mapping and license review; do not copy it blindly.

## 2. Other discovered mechanisms

### SINGULYAR — intent composition bridge

File: `ДОКУМЕНТЫ/ЕДИНОЕ_ОКНО/EMERGENT/integrations/intent-composition-panel.js`  
Blob SHA: `2c1a5e5108b94fd5c9fc6117a4578068f7b268ff`

A bridge that enriches an existing intent result with suggested routes instead of replacing the existing handler. Its header explicitly prohibits network, storage and automatic sending, uses DOM text APIs rather than innerHTML, and requires regression testing on a pinned commit before integration. This is a useful adapter pattern: augment an existing owner rather than replace it. The routes themselves are communication-specific and should not be imported into AAPS.

### SINGULYAR — trusted adapter registration

File: `ДОКУМЕНТЫ/ЕДИНОЕ_ОКНО/EMERGENT/emergent-communicator/core/registry.py`  
Blob SHA: `7741c7d10b9a27e6cca50155ee8c4f2e93bb2ab9`

The adapter registry verifies a manifest with a TrustStore before changing the graph. The code comment states fail-closed behavior: if signature/chain/revocation verification fails, the graph remains unchanged. This is a strong candidate pattern for AAPS plugin/renderer/model/validator adapter registration: validate trust and revocation before exposing capabilities.

### SINGULYAR — composition studio / Reve research interface

File: `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/reve_sdk_delivery/ladom-composition-studio.html`  
Blob SHA: `be21a670aff295d8376705b5f707b23dc7ccaf79`

A local composition editor with draggable/resizable normalized regions, region labels/prompts, JSON import/export and no network/API token. Its own UI states that the local JSON is not guaranteed to match the Reve SDK wire format and that it does not generate images. This can inform C12's interactive composition exploration and pre-generation review. It is not a connected Reve client and must not be described as one.

### SINGULYAR — animatic pilot

File: `apo-chemu/pilot-001-animatic.html`

The repository tree confirms an animatic pilot artifact exists. This is a concrete lead for C14 reuse, but its full behavior, schema, tests and provenance have not yet been audited in this wave. Treat it as a candidate, not an accepted production component.

### POLYMATH OS — canonical repository delivery pipeline

File: `tooling/pipeline/README.md`  
Blob SHA: `1b3729a6cf60aae7df9bf31bcccfa2a83e67ae19`

A reusable nine-step repository delivery mechanism: idempotent clone/repair, short-lived feature branch, signed Conventional Commits/DCO, verify gate blocking push on failure, retry-aware push, PR/merge and fresh-clone post-push audit with checksum verification. Its README reports 13/13 offline self-tests. This should be reused as AAPS documentation/repository-change governance rather than creating a new bespoke write-to-repo lifecycle. Reported tests should be rerun before relying on them.

### COMMONS — organ registry and pipeline evidence

File: `organs/registry.yaml`  
Blob SHA: `e53d687998bb0dc857e56c2053b4faef2e37598c`

A structured registry describing systems, roles, integration modes and statuses (dependency, adapter, external, reference, substrate, education). It can inform AAPS's mechanism inventory schema: every candidate should have an owner, role, integration mode, status and evidence. It is a registry of COMMONS organs, not AAPS cycles.

The tree also exposes `specs/SPEC-0007-pipeline.md`, `spikes/s2-cycle/`, `spikes/s3-orchestration/` and tests. These are leads for further inspection; they are not yet assessed as AAPS-ready mechanisms.

## 3. False-positive control

SINGULYAR also contains `ДАННЫЕ/ЧИСТОВИКИ/registry.json`, but it is an artist track/LRC registry, not a Master Cycle Registry. The name match is not semantic evidence. It must not be imported into AAPS.

## 4. Reuse map for AAPS

| AAPS need | Existing donor | Reuse assessment | Boundary |
|---|---|---|---|
| Compose a plan from capabilities before adding modules | SINGULYAR crystal composition | Strong pattern candidate | Adapt semantics to shots, assets, constraints and production capabilities; not a direct C12 implementation |
| Human approval / no silent action | SINGULYAR composition and intent bridge | Strong pattern candidate | Preserve explicit human choice for creative and release gates |
| Trusted plugin/renderer/validator registration | SINGULYAR trusted adapter registry | Strong pattern candidate | Extend only after signature, provenance, permission and revocation contract audit |
| Composition layout exploration | LADOM composition studio | Prototype candidate | Normalize regions and prompts into a versioned Composition Blueprint; confirm Reve API separately |
| Storyboard/animatic | SINGULYAR animatic pilot | Unverified candidate | Inspect source, schema, timeline model and test evidence before deciding |
| Repository updates / CI gate / post-write audit | POLYMATH OS pipeline | Strong reuse candidate | Reuse existing tool and governance; no second AAPS push engine |
| Inventory of capabilities and integration modes | COMMONS organ registry | Strong schema reference | AAPS needs its own cycle/artifact registry; do not treat COMMONS organ IDs as AAPS IDs |

## 5. Architectural consequences

1. C12 should be a formal composition contract and planning layer. It may adopt SINGULYAR's compose-from-primitives principle, explicit human choice, capability checks, visible fallback and trace/provenance semantics. It must still own animation-specific Composition Blueprint schemas.
2. Adapter onboarding should use a trust-first registry pattern: a failed trust/revocation check leaves the capability graph unchanged.
3. C14 should inspect and potentially adapt the existing animatic pilot before building another timeline/editor.
4. AAPS repo-writing and documentation workflows should reuse POLYMATH OS delivery mechanisms where access and policy allow; do not build a parallel commit/push/verify engine.
5. The inventory format should distinguish cycle, artifact, primitive/capability, adapter, external service and prototype. Similar names do not imply interchangeable semantics.
6. Each reuse decision must include exact source SHA, license, tests, runtime status, owner, adapter boundary and rollback plan.

## 6. Next verification tasks

- Inspect the full SINGULYAR composition module and its tests; identify invariants and license.
- Inspect LADOM studio and animatic pilot behavior, schemas and test coverage.
- Inspect SINGULYAR's communicator capability/trust contracts and the full adapter manifest schema.
- Inspect COMMONS SPEC-0007 and orchestration spikes; compare against PROD-024.
- Inspect Task Graph Propagator source and tests; determine whether it already supplies DAG propagation, cycle detection, impact analysis or only a narrower function.
- Search remaining repositories for visual production, asset provenance, render queues, media validation and release gates.
- Reconcile all candidate donors against C12–C17/I74/I75 once canonical specifications are available.

## 7. Confidence and limitations

Directly read: SINGULYAR composition module, intent composition bridge, trusted adapter registry, LADOM studio; POLYMATH OS pipeline README; COMMONS organ registry. The animatic pilot was identified by tree path but not yet fully audited. No code was executed, tests were not run, and license compatibility was not independently verified. These are reuse candidates, not approved dependencies.

**Bottom line:** AAPS does not need to invent the general principle of capability composition, human-controlled choice, trusted adapter registration, or repository delivery governance. These patterns already exist in the user's ecosystem. The correct next step is contract-level adaptation and verification, not wholesale copying and not another new engine.
