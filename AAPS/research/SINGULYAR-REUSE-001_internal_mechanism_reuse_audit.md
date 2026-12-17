# SINGULYAR-REUSE-001 — Internal Mechanism Reuse Audit

**Date:** 2026-12-17  
**Status:** VERIFIED DISCOVERY / PROPOSED REUSE MAP — not an integration approval.  
**Source of truth inspected:** `rtynbirf/singulyar`, branch `rumu`, not the historical `main` branch. The live README identifies the current house beat as v11.82, “КОММУНИКАТОР ЧЕЛОВЕКА”.  
**Purpose:** prevent AAPS from rebuilding mechanisms that already exist in the user's SINGULYAR ecosystem.

## 1. Executive finding

SINGULYAR is a substantial existing Human-First communication and information architecture. It already contains mechanisms relevant to human intent, identity, preferences, accessibility, representation, relationships, communication channels, transport abstraction, object manifests, event/session contracts, append-only evidence and policy-controlled actions.

**AAPS rule resulting from this audit: reuse and adapt these mechanisms before designing new ones.** This is an internal source-of-prior-art audit, not a claim that the karaoke product can be copied wholesale into an animation production system.

The prior PROD-024 and planned Quality Intelligence work must therefore be re-scoped against these existing mechanisms before any new subsystem or cycle is proposed.

## 2. Source verification and branch discipline

The supplied live URL is:
- https://rtynbirf.github.io/singulyar/index.html

Repository:
- https://github.com/rtynbirf/singulyar

Inspected branch:
- https://github.com/rtynbirf/singulyar/tree/rumu

The `rumu` README reports v11.82 “КОММУНИКАТОР ЧЕЛОВЕКА” and identifies the relevant doors and contracts. The repository's `main` README contains older/historical state and must not be used as the current implementation baseline without explicit comparison. This audit therefore cites `rumu` paths.

Key source files inspected:
- `README.md`
- `AGENTS.md`
- `docs/КРУГ_ВОПРОСОВ.md`
- `docs/АРХИТЕКТУРА.md` (use as architectural orientation; its header is older than the current README)
- `СИНГУЛЯР_19_ЧЕЛОВЕК.html`
- `СИНГУЛЯР_21_ОБЩЕНИЕ.html`
- `СИНГУЛЯР_22_СВЯЗЬ.html`
- `СИНГУЛЯР_30_ТКАНЬ.html`
- `СИНГУЛЯР_53_СВЯЗЬ_ЧЕЛОВЕКА.html`
- `js/контракты.js`
- `data/контракты.json`

## 3. Existing mechanisms and AAPS reuse map

| SINGULYAR source | Existing responsibility evidenced in source | AAPS reuse target |
|---|---|---|
| Human-first doctrine / `docs/КРУГ_ВОПРОСОВ.md` | Human asks, sets direction and decides; machine assists but does not replace the human. Distinguishes individual, community and humanity-wide question scales. | Human authority model, creative intent ownership, review and escalation policy. |
| Door ·19 ЧЕЛОВЕК | Device capability detection + personal preferences + context; automation proposes, person can override; local non-exportable ECDSA P-256 identity; invitations and relationships. | User/reviewer identity, capability-aware interfaces, preferences, role/authority boundaries. Do not equate an animation character identity with a human account identity. |
| Door ·21 ОБЩЕНИЕ | One semantic event can be represented as text, Braille, speech or vibration; receiver preferences govern representation; no classification of people into disability modes. | Accessible production console, review comments, alerts, task status and approval representation. |
| Door ·22 СВЯЗЬ | Multiple communication channels and fallback routes; channel selection remains subordinate to human choice. | Notifications, human review handoffs, remote collaboration and communication adapters. |
| Door ·30 ТКАНЬ | Person → relationship → object → representation → transport → memory; manifest before bytes, integrity checking, explicit accept/reject, append-only history; MEANING ≠ TRANSPORT. | Artifact exchange, review packets, immutable manifests, transport adapters, provenance and acceptance workflow. |
| Door ·53 СВЯЗЬ ЧЕЛОВЕКА | Intent-first communication contour; local contacts/preferences/journal and export/import; explicit transport state progression; P2P extension. | Human task-intent capture, approval requests, status transparency, local-first interaction model. |
| Door ·54 ПИР | Live peer-to-peer rooms / direct communication path as described by current README. | Optional real-time review/collaboration adapter, subject to security and deployment validation. |
| Contracts V1 (`js/контракты.js`, `data/контракты.json`) | Capability registry (default-deny), intent/result envelope, object manifest, representation, session event, evidence; known states, honest UNKNOWN, validators and test guardians. | Shared AAPS contract vocabulary and control-plane primitives; extend only with compatibility/versioning rather than inventing parallel primitives. |
| Door ·42 КОЛОНКА (README) | Existing DAG, Policy Gate and hash-audit are explicitly named. | Inspect before proposing new general DAG/policy/audit mechanisms in PROD-024. |

## 4. Important implementation detail: ·53 is not the whole live transport stack

The ·53 page describes itself as a prototype/contour and explicitly distinguishes its local intent/journal layer from live communication via ·54. It includes a delivery-state sequence:

`draft → locally_saved → queued → transport_attempted → accepted_by_transport → recipient_acknowledged`

The page explicitly warns that transport acceptance is not proof that the recipient read the message; only recipient acknowledgement establishes that acknowledgement. The inspected page also states that E2EE payload encryption over the channel was not enabled in the described prototype step. Therefore:

- Do not claim that every ·53 path is end-to-end encrypted.
- Do not collapse local save, queued, transport acceptance and recipient acknowledgement into one “sent” status.
- Reuse the honest state-machine pattern in AAPS, but define AAPS-specific delivery and artifact-acceptance states.
- Verify current branch code and live behavior before claiming later changes have closed any stated prototype gap.

## 5. Reusable architectural principles

1. **Human intent precedes machine routing.** The system may interpret and propose; the human owns the intention and consequential decision.
2. **MEANING ≠ TRANSPORT.** Domain meaning and contracts must survive tool/provider/transport changes.
3. **REPRESENTATION ≠ OBJECT.** A representation is not the canonical artifact itself.
4. **PERSON ≠ DEVICE.** Human identity, device capability and session identity are distinct entities.
5. **Explicit consent and default-deny.** No capability record means no permission; revoke must take effect.
6. **UNKNOWN is a real state.** Do not invent success or silently coerce unknown states.
7. **Evidence before assertion.** A claim requires a test, measurement, screenshot, live run or other traceable evidence.
8. **Append-only history.** Preserve event and decision history; corrections create new events/versions.
9. **Human choice outranks automation.** Capability detection informs a proposal; personal preference and explicit choice take precedence.
10. **Transport adapters do not own meaning.** Channels carry typed objects; they do not redefine them.

## 6. Consequences for AAPS / corrections to prior research

### PROD-024 — Production Intelligence & Autonomous Pipeline Orchestration

Keep the research question about production-wide coordination, but do not assume all primitives are missing. Reassess the proposed components as follows:

- **Intent envelope, capability registry, known states, object manifest, evidence contract:** reuse/adapt SINGULYAR Contracts V1 as candidate shared primitives.
- **Human identity, preferences, capability-aware interaction:** reuse/adapt ·19 concepts; keep production roles and approval authority as AAPS-specific policy.
- **Human-readable alerts and review representation:** reuse/adapt ·21.
- **Communication and fallback adapters:** reuse/adapt ·22.
- **Artifact transport, manifest, integrity and append-only event concepts:** reuse/adapt ·30.
- **Human review intent and honest handoff states:** reuse/adapt ·53 patterns.
- **Real-time review room:** evaluate ·54 only if the production use case needs it.
- **DAG / policy / hash audit:** inspect ·42 before creating or selecting another mechanism.
- **Durable workflow engine, distributed scheduling, render-farm scheduling and DCC integrations:** remain open questions; the inspected sources do not prove these are already solved by SINGULYAR.

Temporal, OpenCue, Argo and AYON remain external candidates only for demonstrated gaps. They must not be selected simply because they are prominent tools.

### Planned Quality Intelligence research

Do not start by inventing a new “Quality OS”. First inventory:
- Contracts V1 evidence type and validators;
- ·42 Policy Gate and hash-audit;
- ·30 manifest/integrity and accept/reject controls;
- existing SINGULYAR test guardians, CI and audit practice;
- AAPS existing quality gates and Visual Identity / Visual Bible / C16 controls.

Only the domain-specific quality intelligence absent from both systems should be proposed as new work. Artistic quality, character continuity and animation-specific acceptance remain AAPS domain responsibilities unless a concrete existing mechanism is found.

## 7. What must not be copied blindly

- SINGULYAR is an offline-first human communication product; AAPS is an animation production system. Reuse contracts and patterns, not product-specific UI or assumptions.
- Human identity (·19) is not character identity (I74). Keep the namespaces and authority models separate.
- Human communication representation (·21) is not cinematic composition, camera framing or animation performance.
- Message transport states (·53) are not render/task states. Adapt the state-machine method, not the literal state names.
- P2P privacy/security properties do not automatically satisfy production storage, studio collaboration or asset licensing requirements.
- A prototype or README claim is not proof of a fully implemented or security-audited capability. Preserve evidence labels and verify tests/runtime before integration.

## 8. Required next step: mechanism-first audit

Before authoring any new AAPS cycle or subsystem:

1. Inventory AAPS existing cycles and artifacts.
2. Inventory SINGULYAR mechanisms and contracts that may be reused.
3. Map each requirement to an existing owner and source artifact.
4. Classify each candidate as **reuse unchanged / adapt / integrate by adapter / gap / not applicable / unknown**.
5. Record evidence and version/branch.
6. Only then propose new components for confirmed gaps.
7. Keep proposed architecture separate from accepted laws until owner approval.

This becomes the default discovery workflow for AAPS research.

## 9. Status and evidence boundary

**Verified by repository source inspection:** branch `rumu` README state; listed source files exist and contain the summarized concepts; the contracts file defines the six named V1 contract types; ·19, ·21, ·30 and ·53 source pages contain the described Human-First/representation/transport/intent mechanisms.

**Not verified in this audit:** a full runtime security audit, complete end-to-end behavior of every door, production integration with AAPS, all current test results, or the completeness of the full SINGULYAR repository inventory.

**Decision:** adopt the mechanism-first reuse rule for AAPS research. Do not mark any SINGULYAR mechanism as integrated into AAPS until a separate adapter/contract mapping and acceptance test are approved.

## 10. Primary references

- Live SINGULYAR: https://rtynbirf.github.io/singulyar/index.html
- Current source branch: https://github.com/rtynbirf/singulyar/tree/rumu
- Current README: https://github.com/rtynbirf/singulyar/blob/rumu/README.md
- Human-first identity: https://github.com/rtynbirf/singulyar/blob/rumu/%D0%A1%D0%98%D0%9D%D0%93%D0%A3%D0%9B%D0%AF%D0%A0_19_%D0%A7%D0%95%D0%9B%D0%9E%D0%92%D0%95%D0%9A.html
- Communication representations: https://github.com/rtynbirf/singulyar/blob/rumu/%D0%A1%D0%98%D0%9D%D0%93%D0%A3%D0%9B%D0%AF%D0%A0_21_%D0%9E%D0%91%D0%A9%D0%95%D0%9D%D0%98%D0%95.html
- Communication channels: https://github.com/rtynbirf/singulyar/blob/rumu/%D0%A1%D0%98%D0%9D%D0%93%D0%A3%D0%9B%D0%AF%D0%A0_22_%D0%A1%D0%92%D0%AF%D0%97%D0%AC.html
- Human Information Fabric: https://github.com/rtynbirf/singulyar/blob/rumu/%D0%A1%D0%98%D0%9D%D0%93%D0%A3%D0%9B%D0%AF%D0%A0_30_%D0%A2%D0%9A%D0%90%D0%9D%D0%AC.html
- Human communication contour: https://github.com/rtynbirf/singulyar/blob/rumu/%D0%A1%D0%98%D0%9D%D0%93%D0%A3%D0%9B%D0%AF%D0%A0_53_%D0%A1%D0%92%D0%AF%D0%97%D0%AC_%D0%A7%D0%95%D0%9B%D0%9E%D0%92%D0%95%D0%9A%D0%90.html
- Contracts V1: https://github.com/rtynbirf/singulyar/blob/rumu/js/%D0%BA%D0%BE%D0%BD%D1%82%D1%80%D0%B0%D0%BA%D1%82%D1%8B.js
- Contracts registry: https://github.com/rtynbirf/singulyar/blob/rumu/data/%D0%BA%D0%BE%D0%BD%D1%82%D1%80%D0%B0%D0%BA%D1%82%D1%8B.json
- Human's role / noosphere: https://github.com/rtynbirf/singulyar/blob/rumu/docs/%D0%9A%D0%A0%D0%A3%D0%93_%D0%92%D0%9E%D0%9F%D0%A0%D0%9E%D0%A1%D0%9E%D0%92.md
