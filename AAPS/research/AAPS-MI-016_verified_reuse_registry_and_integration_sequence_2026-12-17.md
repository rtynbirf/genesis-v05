# AAPS-MI-016 — Verified Reuse Registry & Integration Sequence

**Date:** 2026-12-17  
**Status:** SOURCE-VERIFIED INVENTORY / P0 CI PASSED / P1–P2 OWNER-GATED  
**Machine-readable registry:** `AAPS/architecture/reuse_registry.v0.1.0.json`  
**Production authority:** none granted

## 1. Decision

AAPS will not implement parallel generic quality gates, dependency graph mathematics, human communication routing, or capability composition. The inspected ecosystem already has source-backed owners for these concerns. AAPS is the animation-domain composition and observation layer; it must consume donor capabilities through narrow, versioned interfaces and preserve the donor's authority over its own state.

This record is an actionable reuse map, not approval to deploy live integrations.

## 2. Reuse register

| Concern | Existing owner | Evidence / maturity | AAPS disposition |
|---|---|---|---|
| Production quality gates and release acceptance | GENESIS | G0–G7 specification, validator and pipeline manifest source inspected | Reuse existing read-only GENESIS adapter; never infer signoff or mutate source |
| Generic DAG mathematics | COMMONS TaskGraph | Accepted SPEC-0011 and pinned package commit | Reuse existing pinned read-only adapter; require explicit, sourced graph and durations |
| Capability discovery and human-preference-aware routing | SINGULYAR Adapter OS | Source-verified prototype v0.1; harness not executed in this audit | Architectural reference; verify harness and owner boundary before adapter work |
| Human review communication | SINGULYAR ·53 adapter contract | Versioned contract source retrieved; live security posture not fully verified | Use contract shape as reference; no live sends until consent, security, persistence and audit are verified |
| Declarative composition primitives | SINGULYAR Crystal composition extension | Source-verified, explicitly non-normative extension | Reuse design patterns only; not a canonical C12 specification or production engine |

Exact source paths, immutable blob SHAs, maturity and restrictions are machine-readable in the registry.

## 3. Integration order

### P0 — Preserve the two existing read-only adapters — PASSED

Completed by GitHub Actions run [50152505116](https://github.com/rtynbirf/genesis-v05/actions/runs/50152505116) on commit `267c623b8110aa04537fcd8dcc8a7cd3673dcd9f`.

Verified steps: fetch pinned COMMONS commit, validate reconstructed registry, run AAPS tests with `AAPS_COMMONS_ROOT` set, run the separately discovered GENESIS adapter tests, and compile AAPS tooling/adapters. The workflow was corrected after finding that GENESIS tests were outside the original discovery root. Full evidence is recorded in [MI-017](AAPS-MI-017_p0_adapter_verification_execution_report_2026-12-17.md) (relative link from this research document: `AAPS-MI-017...` lives in the same research directory; see README for canonical link).

This proves the configured CI suite at that commit, not production readiness or live external transport.

### P1 — Establish a human review contract, not a new communicator

Source recovery is now documented in [MI-018](AAPS-MI-018_singulyar_human_communication_reuse_assessment_2026-12-17.md). The SINGULYAR `ПАКЕТ_v0.1` provides architecture, a versioned object schema, consent and adapter contracts, a threat model and a local-only prototype. The prototype stores plaintext in localStorage and has no E2EE or real network delivery.

1. Reconcile the v0.1 object schema with the separate v1.0-final adapter contract.
2. Keep review intent and content independent of the delivery channel.
3. Probe and prepare without transmitting.
4. Require explicit per-object human consent before send.
5. Store the communication object ID and observe status separately from approval.
6. Support cancellation and explicit error states.
7. Do not implement a live channel until SINGULYAR owner approval, security, consent persistence, replay/idempotency and audit behavior are verified.

### P2 — Use capability composition as a pattern

1. Inspect Crystal's normative core, capability schema consumers and composition tests.
2. Keep AAPS cycle semantics and contracts owned by AAPS.
3. If an adapter is needed, request a versioned SINGULYAR-owned interface rather than copying the extension.
4. Keep a proposed manifest distinct from an executable production command.

## 4. Quality coverage boundary

Quality is not a new universal engine. It is an evidence view over domain-owned checks:
- GENESIS owns its concrete production gate acceptance and release blocking.
- Character, visual, audio, narrative and continuity criteria remain with their authoritative domain artifacts and production owners.
- AAPS may aggregate results, source references, timestamps, signoff and unresolved findings.
- AAPS must not silently rewrite source verdicts or turn technical PASS into human approval.

## 5. Stop/go criteria

No live integration proceeds until:
- donor source identity is pinned;
- contract version and owner are explicit;
- read/write boundary is tested;
- failure, cancellation, retry and idempotency behavior are defined;
- provenance and evidence retention are tested;
- security and consent requirements are satisfied where human communication is involved;
- AAPS owner approves the adapter proposal.

## 6. Current blockers and honest status

- Original Master Cycle Registry and complete original C12–F28 contracts remain unrecovered in the checked source scope.
- COMMONS adapter tests and GENESIS adapter tests have been authored, but this operation has not executed a clean checkout of the exact repository.
- SINGULYAR Adapter OS test harness has not been executed in this operation.
- The ·53 contract is available; that alone does not establish a secure, production-ready channel implementation.
- SINGULYAR composition.mjs is explicitly non-normative and does not establish C12 authority.

## 7. Immediate next engineering task

P0 CI verification is complete. The next safe increment is **P1 contract reconciliation**: compare the SINGULYAR v0.1 object schema with its v1.0-final adapter contract and inspect the ·53 implementation's actual consent, persistence, cryptography and transport behavior. Prepare a read-only AAPS review-event mapping only after owner boundaries are confirmed. Do not send live notifications or create a parallel communicator. In parallel, continue P2 Crystal composition review without copying its non-normative extension.

**Conclusion:** reuse has moved from a principle to a source-pinned inventory with concrete owners, interfaces, restrictions and a verification sequence. The next step is to prove the adapters already written—not to build another platform.
