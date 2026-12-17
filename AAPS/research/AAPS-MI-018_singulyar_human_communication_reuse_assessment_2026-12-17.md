# AAPS-MI-018 — SINGULYAR Human Communication Reuse Assessment

**Date:** 2026-12-17  
**Evidence class:** HISTORICAL (source-pinned on SINGULYAR/rumu)  
**AAPS authority:** Design reference only; no live communicator integration authorized  
**Owner:** `rtynbirf/singulyar`

## 1. New source recovered

The relevant source is not only the earlier `v1.0-final/spec/04-ADAPTER-CONTRACT.md`. The `rumu` branch contains a complete working pack:

`ДОКУМЕНТЫ/СВЯЗЬ_ЧЕЛОВЕКА/ПАКЕТ_v0.1/`

The pack README explicitly describes it as an integration prototype and engineering documentation for the existing SINGULYAR «Дом дверей», not a separate product or a functioning global telephone network.

### Source-pinned artifacts

| Artifact | Blob SHA | Evidence |
|---|---|---|
| `README_RU.md` | `6c897517344cf0408ab933070fbfbe05c87a4995` | Declares local-only prototype and honest implementation limits |
| `spec/00-ARCHITECTURE.md` | `a9fa29cfe623a48070ad32456d66388d16d48bae` | Intent, representation, relationship, manifest, transport, policy/consent, storage and audit layers |
| `spec/01-REQUIREMENTS.md` | `21f91516bdad5f049872cc9aa30b2fe4c6d76111` | Functional and non-functional requirements; explicit v0.1 exclusions |
| `spec/02-THREAT-MODEL.md` | `86945603ec613c114dbec31b7ab7d58131e34bb9` | Threats, privacy boundaries and pre-production security requirements |
| `spec/03-PROTOCOL.md` | `713a1534eac7d8c37a55e609d87c2e4da3bafe33` | Proposed object envelope, delivery evidence and state machine |
| `spec/04-ADAPTER-CONTRACT.md` | `1e44e714fdce4bd1d61fc206036ab1bdb2a9cb2e` | Adapter metadata, probe/prepare/send/status/cancel/close operations and error vocabulary |
| `spec/object.schema.json` | `4b446b2c4e5505169ff271822e515dfb10ba3af7` | JSON Schema for `singulyar.object.v0.1` |
| `tests/ACCEPTANCE.md` | `690d3766f325a5a4e1de3a68322c0d21f2a99ba6` | Manual acceptance requirements; checkboxes are not evidence of completion |
| `tests/validate_bundle.py` | `a15abda3c02120f55f2e1ed0f45706087127a228` | Static bundle/schema/prototype-marker validator |
| `integration/DOOR-INTEGRATION.md` | `c80437bf5f59562efbe27d2b0546d76f380dc000` | Minimal overlay integration rules for existing Door index |
| `prototype/index.html` | `b6aa1081428a4650cfee6e07227846219d97ced6` | Local browser prototype |

The earlier `v1.0-final/spec/04-ADAPTER-CONTRACT.md` remains a separate source artifact (blob `ed971754eee36318bf5787f98eb29e49db930e13`). Do not silently conflate the two package versions.

## 2. What the pack actually provides

### Architecture / contract-level capabilities
- Intent is independent from representation and transport.
- Human preferences and consent are explicit; accessibility settings are not treated as diagnoses.
- Contact relationship states are distinguished (added, invited, trusted).
- Object manifest supports type, size, MIME, SHA-256, author, retention and schema version.
- Delivery state is evidence-based: `draft → locally_saved → queued → attempting → accepted_by_transport → acknowledged_by_recipient → read_receipt_optional`, with `cancelled`, `failed`, and `expired` terminal states.
- Adapter contract separates `probe()`, `prepare()`, `send()`, `getStatus()`, `cancel()`, and `close()`.
- Consent is scoped; a send requires explicit consent.
- Idempotency and truthful delivery receipts are part of the proposed protocol.
- External operators, costs, data collection, retention and disable path must be visible.

### What the v0.1 prototype actually implements
- Local browser UI for contacts and messages.
- Local intent record and availability/preferences profile.
- Local JSON export/import.
- Local state display and adapter catalogue.

The pack README says the prototype stores data in browser `localStorage`, in plaintext, and is not encrypted. It does not provide real cross-device delivery.

## 3. Explicit non-capabilities / security boundary

The source explicitly states:
- no end-to-end encryption in v0.1;
- local journal is not encrypted;
- no WebRTC/P2P transport in the UI;
- no signaling server, TURN relay, push or cross-device synchronization;
- no real email hosting, SMS, PSTN, phone number or eSIM provisioning;
- no real payment transfer;
- no secure cloud recovery.

The threat model warns against false claims of anonymity, untrackability, invulnerability, guaranteed remote deletion or E2EE. It requires a reviewed cryptographic library/protocol, key lifecycle, independent security review, replay testing, XSS/CSRF/IDOR testing, dependency audit/SBOM, recovery and incident-response planning before production.

The acceptance checklist contains manual checks; its presence does not mean they have passed. The bundle validator checks required files, schema parsing, selected UI honesty/accessibility markers and external script tags. It is not a security audit or proof of network delivery.

## 4. AAPS reuse decision

**Reuse the SINGULYAR contract and semantics; do not build a parallel communicator. Do not send live AAPS notifications through this prototype.**

Candidate mapping:
- AAPS review item → SINGULYAR communication-object intent (proposed mapping; not yet a formal shared schema).
- AAPS evidence links → object manifest/evidence references, with immutable source locators.
- Human recipient and preferred channel → SINGULYAR relationship and adapter selection layer.
- Explicit consent → required gate before any send operation.
- Delivery state → observable communication lifecycle; delivery is never equivalent to human approval.
- AAPS approval/signoff → remains in AAPS/GENESIS approval authority, never inferred from message delivery or read receipt.

AAPS must not copy SINGULYAR's local storage, transport selector, UI or communicator core. SINGULYAR remains owner of its communication object, consent and transport contract. AAPS should define only the domain-specific review payload and an adapter mapping once the donor owner approves a versioned interface.

## 5. Safe integration sequence

1. **Now — read-only mapping:** AAPS records the source-pinned pack and maps required communication semantics. No network calls.
2. **Contract review:** reconcile the v0.1 object schema and v1.0-final adapter contract; identify version compatibility and canonical owner.
3. **Security verification:** inspect key management, persistence, cryptography and live transport implementations. Current pack explicitly says these are not production-complete.
4. **Owner-approved adapter:** SINGULYAR supplies/approves a versioned adapter interface; AAPS implements only a narrow mapping layer if required.
5. **Consent-gated pilot:** probe and prepare only. Any real send must require explicit, per-object human consent and return a durable object ID/status.
6. **Acceptance:** verify cancellation, retry/idempotency, replay resistance, audit retention, recipient identity, privacy and accessibility before any live deployment.

## 6. Required compatibility questions

- Is `ПАКЕТ_v0.1` the maintained source of truth, or is it an archival/working proposal?
- How does its `singulyar.object.v0.1` envelope relate to the separate v1.0-final adapter contract?
- Which implementation owns consent persistence and object state transitions?
- Is any production transport actually implemented, reviewed and maintained?
- What security guarantees and threat-model mitigations are demonstrated by tests, not only described in documents?

Until answered, maturity remains `prototype_local_only_security_and_transport_unverified`.

## 7. Conclusion

SINGULYAR already provides the right architectural direction for human communication: human intent first, representation/transport separation, explicit consent, object manifests, truthful state transitions, cancellation and adapter-owned delivery evidence.

The recovered v0.1 pack is **not a secure live communicator**. It is a local prototype plus a substantial contract and threat-model package. AAPS should reuse its architecture and wait for an owner-approved, security-verified adapter rather than create another communicator or falsely claim live delivery.
