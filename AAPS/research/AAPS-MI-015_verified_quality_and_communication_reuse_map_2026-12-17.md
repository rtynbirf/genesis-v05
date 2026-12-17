# AAPS-MI-015 — Verified Quality & Human-Communication Reuse Map

**Date:** 2026-12-17  
**Status:** SOURCE-VERIFIED INVENTORY; INTEGRATION PROPOSALS ONLY  
**Scope:** GENESIS production quality gates, SINGULYAR Adapter OS / human communication contracts, COMMONS TaskGraph  
**No production mutation, signoff, dispatch or release performed.**

## 1. Executive result

The inspected ecosystem already contains the core mechanisms that AAPS was at risk of duplicating:

1. GENESIS owns the concrete production acceptance gates, evidence checks, gate ordering and release block for the «А ПОЧЕМУ?» production.
2. SINGULYAR owns reusable human-first communication concepts: capability-aware adapters, meaning/transport separation, explicit consent before send, observable object states, cancellation and channel error vocabulary.
3. COMMONS owns generic dependency-graph mathematics through TaskGraph SPEC-0011 and the pinned taskgraph package.
4. AAPS already has read-only adapters for GENESIS and COMMONS. These are integration boundaries, not new owners of the donor functions.

**Decision:** do not create a separate AAPS Quality Engine, generic DAG engine, or human communicator. Build an evidence-preserving quality view and approval workflow by composing the existing owners through narrow, versioned adapters.

## 2. GENESIS: verified production-quality owner

### Exact source evidence

| Artifact | Ref | Blob SHA | What it establishes |
|---|---|---|---|
| `PRODUCTION_GATES_G0_G7.md` | `rtynbirf/genesis-v05@main` | `2cd2b13d07aea97f2ddb10e0b4142554688d3c5c` | Eight ordered production gates and their checklists, inputs, outputs and acceptance rules |
| `validate_pipeline.py` | `rtynbirf/genesis-v05@main` | `eaadb8bf24338517c4c323e53755698324528fc7` | Filesystem evidence checks, status validation, gate order, required artifact and document-marker checks |
| `PRODUCTION_PIPELINE.json` | `rtynbirf/genesis-v05@main` | `6dde1ad9ed1020e8a4b739859092e610586bef7a` | Current source-state snapshot for three production products |
| `PILOT_001_ANIMATIC_REPORT.md` | `rtynbirf/genesis-v05@main` | `d1b7e75ef1f0082b3b9b635b6dd096660d1b57e8` | Concrete G5 animatic checklist evidence and recorded issue ZAM-010 |

### Gate ownership and meaning

GENESIS G0–G7 are production gates, not AAPS cycle IDs:
- G0 scientific idea / source claims;
- G1 safety;
- G2 screenplay;
- G3 direction and visual continuity;
- G4 audio;
- G5 animatic;
- G6 final master and derivatives;
- G7 release fixation and provenance.

The gate specification expressly separates a gate's PASS from human signoff. PASS means required artifacts exist and the gate checklist was self-checked. Human acceptance is a separate `signoff` field and is required before the next production stage. The validator checks evidence files, ordering, required documents and required markers. Its exit code 1 means work is ongoing or has violations; it is not automatically a broken configuration.

### Independently recounted current manifest snapshot

Parsed directly from blob `6dde1ad9ed1020e8a4b739859092e610586bef7a`:

| Source gate status | Count |
|---|---:|
| PASS | 15 |
| BLOCKED | 1 |
| NOT_STARTED | 8 |
| Total gate records | 24 |
| Null signoff fields | 21 |

There are three products, each with G0–G7. The only populated signoff values are the three G3 visual-canon signoffs. For product `apo-chemu-001`, G6 is BLOCKED and G7 is NOT_STARTED. This is a source-state observation, not an AAPS approval or production-readiness percentage.

### Reuse boundary

AAPS may:
- read the GENESIS manifest through `AAPS/integrations/genesis/read_only_adapter.py`;
- preserve source commit, gate status, evidence references, reporter, note and signoff separately;
- display missing signoff distinctly from source PASS;
- link a gate to its source evidence without claiming the file was independently verified.

AAPS must not:
- rewrite GENESIS statuses or evidence;
- infer signoff from PASS;
- turn the GENESIS validator's exit code 1 into an adapter failure;
- equate G0–G7 with C12–F29;
- approve or release a product.

The existing read-only adapter has unit tests authored, but the latest code in this research pass was not executed from a clean checkout.

## 3. SINGULYAR: verified human-first adapter and communication patterns

### Adapter OS prototype

| Artifact | Ref | Blob SHA |
|---|---|---|
| `БИБЛИОТЕКИ/adapter-os/README.md` | `rtynbirf/singulyar@rumu` | `2749b88ecb59b2a8a70a1a8f04ad607a7165faf7` |
| `БИБЛИОТЕКИ/adapter-os/src/core.mjs` | same | `54479a10dc438ce734fa41efa4687502d2921cac` |
| `БИБЛИОТЕКИ/adapter-os/adapters/contracts.mjs` | same | `378ed4b0d42bf8c0e9e63396903d6368063f2f92` |
| `БИБЛИОТЕКИ/adapter-os/tests/run-tests.mjs` | same | `e9fdd69a74c315f16d1cd93487d05d16efa390d1` |

Observed implementation:
- `CapabilityModel` separates capabilities, preferences and context;
- `AdapterRegistry` registers adapters and exposes their statuses;
- `MeaningRouter` selects only READY adapters and respects explicit human preference before automatic ranking;
- deterministic tie-breaking is defined in source;
- status vocabulary distinguishes READY, UNAVAILABLE, PERMISSION_REQUIRED, BROWSER_DEPENDENT, EXPERIMENTAL and UNKNOWN;
- the README documents local/browser/network/experimental/unavailable adapter ledger states.

The README labels this as **prototype v0.1**. The four-test harness source prints PASS 4/4, but this pass only inspected the source; it did not execute the tests. Optional OCR, Whisper, gaze, Braille and Demucs contracts explicitly remain EXPERIMENTAL or require external models/hardware. Do not treat them as ready production services.

### Human communication adapter contract

The SINGULYAR `СВЯЗЬ ЧЕЛОВЕКА` v1.0-final adapter contract was retrieved at:
- path: `ДОКУМЕНТЫ/ПОЛИМАТ_ВИТОК_3/СВЯЗЬ_ЧЕЛОВЕКА/v1.0-final/spec/04-ADAPTER-CONTRACT.md`
- blob SHA: `ed971754eee36318bf5787f98eb29e49db930e13`
- ref: `rtynbirf/singulyar@rumu`

It specifies:
- `probe()`: check channel availability without transmitting data;
- `prepare(intent, recipient)`: evaluate capability, route and cost;
- `send(object, route, consent)`: transmit only if `consent.granted == true`;
- `getStatus(objectId)`: observe machine state;
- `cancel(objectId)`: attempt cancellation;
- explicit errors including UNAVAILABLE, CONSENT_REQUIRED, INVALID_RECIPIENT, RATE_LIMITED and SECURITY_ERROR.

This is a valuable pattern for AAPS human approval notifications, review requests and status reporting. It is not evidence that the AAPS approval workflow is already integrated, nor does the contract alone prove that all channel security features are implemented. The separate ·53 prototype must retain its documented security/maturity limitations.

### Reuse decision

Use SINGULYAR's meaning/transport separation, capability discovery, human preference, consent gate, state observation and cancellation as design constraints for an AAPS communication adapter. Do not copy its router or adapter registry into AAPS. Before a live adapter is proposed, verify the current ·53 implementation, threat model, transport security, consent persistence, replay/idempotency and audit trail.

## 4. COMMONS: verified owner of generic graph mathematics

| Artifact | Ref | Blob SHA |
|---|---|---|
| `specs/SPEC-0011-taskgraph.md` | `rtynbirf/commons@7e2020a686d4e167aefd5b1be296558574d8091d` | `da515cbcdaf3a140611d5ca36c63ffeb13f6b4b8` |
| `taskgraph/__init__.py` | same | `781ebf6f34d9f8f1a1746b24ba774f2dc59c3dc0` |
| `tests/test_taskgraph.py` | same | `1124016db28c7e51d15c287e49245a2972fe5f02` |

SPEC-0011 is marked accepted (spec-before-code), version 0.1.0, dated 2026-11-04. Package version at the pinned commit is 0.51.0. It defines a single semiring-based propagator with DAG sweep, matrix sweep, incremental propagation, cyclic pathsum/closure, makespan, slack, critical path, criticality and crash contour. The upstream test source compares algorithms against brute-force path enumeration and includes 200 randomized DAG cases.

This establishes COMMONS as the candidate owner of generic graph mathematics, not as the owner of AAPS cycle semantics or a production dispatcher. The existing AAPS adapter pins the full upstream commit and module blob SHAs, requires explicit graph input and reports `execution_authorized: false`.

**Critical constraint:** graph scheduling requires explicit, sourced durations and units. Do not fabricate durations or convert UNKNOWN to zero. Until canonical AAPS dependencies and durations exist, use only dependency/structure analysis or explicitly bounded test fixtures; do not publish production ETAs.

## 5. Cross-system ownership map

| Concern | Existing owner | AAPS role |
|---|---|---|
| Domain production quality gates and evidence acceptance | GENESIS | Read-only observation and cross-project reporting |
| Human intent, communication meaning, channel capability and consent patterns | SINGULYAR | Adapter consumer; preserve human choice and consent |
| Generic dependency graph mathematics | COMMONS TaskGraph | Supply verified graph data; interpret output without execution authority |
| AAPS cycle identity and canonical cycle contracts | AAPS, pending original MCR recovery | Preserve partial reconstruction; do not infer missing contracts |
| Project-specific visual bible and character canon | Owning production project (e.g. RUMU) | Reference by versioned project-scoped contract; do not absorb global ownership |
| Actual production execution and release gates | GENESIS / relevant production owner | No new execution authority in this map |

## 6. Proposed minimal integration flow (not yet implemented)

1. Read a GENESIS production snapshot through the existing read-only adapter.
2. Preserve each source gate status, evidence references and human signoff as separate fields.
3. Present a review request through a future SINGULYAR communication adapter, using `prepare` and an explicit consent-bearing `send` only after human choice.
4. Record the communication object ID and observed state; do not interpret delivery as approval.
5. If a human supplies an approved, provenance-labelled dependency graph with explicit durations, pass that graph to the existing COMMONS adapter for analysis only.
6. Return the result and evidence to the human. Do not dispatch production work, alter GENESIS or release assets.

No live connector, message, approval request, schedule or production operation was executed in this assessment.

## 7. Remaining verification gates

- [ ] Execute AAPS GENESIS adapter tests and current-manifest smoke test from clean checkout.
- [ ] Execute AAPS registry validator and test suite from clean checkout.
- [ ] Execute the AAPS COMMONS adapter tests against the exact pinned checkout; confirm the adapter's import pin checks.
- [ ] Execute SINGULYAR Adapter OS harness on `rumu` and record environment/runtime versions.
- [ ] Inspect ·53 full state machine, consent storage, transport security and E2EE limitations before any live human communication integration.
- [ ] Verify whether the human communication adapter contract has a maintained implementation consumer.
- [ ] Keep AAPS cycle-to-GENESIS gate mapping UNKNOWN unless original cycle contracts establish it.
- [ ] Recover original MCR and remaining cycle specifications before generating an executable AAPS production DAG.

## 8. Verdict

AAPS already has enough existing owners to avoid building new generic quality, communication and graph engines. The correct architecture is a thin AAPS evidence and coordination layer over GENESIS, SINGULYAR and COMMONS, each retaining its own domain and authority.

**Status:** source-verified reuse map; not an integration approval, production certification, canonical MCR entry or execution authorization.
