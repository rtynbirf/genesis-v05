# AAPS-MI-010 — Quality Intelligence Reuse & Coverage Audit

**Date:** 2026-12-18  
**Scope:** AAPS Quality Intelligence proposal, GENESIS production QA, POLYMATH OS proven audit/evidence, SINGULYAR communication adapter contract.  
**Method:** inspected source files at pinned repository refs; this is a scoped audit, not a claim that every repository or subsystem was exhaustively tested.

## Executive result

**Do not create a second QA engine.** Existing mechanisms already cover substantial parts of quality control:

1. GENESIS owns project-specific production acceptance gates G0–G7 and a working production validator.
2. POLYMATH OS owns a reusable proven-audit pattern: hash-chain, trust-anchor, optional signature, and evidence-ledger proofs.
3. SINGULYAR owns human-consent-aware communication transport contracts and an evidence schema. It is not a visual/audio QA engine.
4. AAPS should own cross-cycle quality policy, mapping, impact analysis and aggregation only where no donor system already owns the mechanism. AAPS must not override donor acceptance decisions.

## Source evidence

| System | Inspected artifact | Observed capability | Boundary |
|---|---|---|---|
| GENESIS | `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md` | Eight sequential gates covering science, safety, screenplay, direction, sound, animatic, final master and release; evidence paths and separate signoff | Project-specific gate policy; PASS is not human signoff |
| GENESIS | `GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py` | stdlib validator with required-artifact, evidence/card, screenplay, JSON consistency, acceptance honesty and roadmap checks (further checks continue in source) | Existing validator; do not fork or copy into AAPS |
| POLYMATH OS | `runtime/src/proven_audit.py` | Four independent audit pillars: hash-chain integrity, trust anchor, optional Ed25519 signatures, optional evidence ledger; explicit verified/failed/skipped states | Reuse pattern/API only after dependency, license and runtime review; skipped is a visible gap |
| POLYMATH OS | `runtime/schemas/evidence.schema.json` | Typed evidence record with verifier, verdict, observed status, expected/observed fingerprints and note; strict additionalProperties=false | Evidence format is donor-owned; do not silently mutate schema |
| SINGULYAR (rumu) | `ДОКУМЕНТЫ/ПОЛИМАТ_ВИТОК_3/СВЯЗЬ_ЧЕЛОВЕКА/v1.0-final/spec/04-ADAPTER-CONTRACT.md` | probe / prepare / consent-gated send / getStatus / cancel; explicit unavailable, consent, recipient, rate-limit and security exceptions | Communication transport contract, not production quality acceptance |
| SINGULYAR (rumu) | `БИБЛИОТЕКИ/рантайм-намерений/schemas/evidence.schema.json` | Strict evidence record with PASS/FAIL/INCONCLUSIVE and PRESENT/ABSENT/UNAVAILABLE | Similar but not identical to POLYMATH OS schema; preserve both source schemas |

## Quality capability coverage

| Capability | Existing owner | AAPS action | Status |
|---|---|---|---|
| Project production gates | GENESIS | Consume read-only; never re-implement G0–G7 | EXISTING |
| Artifact presence and structural checks | GENESIS validator | Reuse validator output/evidence through adapter | EXISTING |
| Scientific claim evidence and scope | GENESIS G0 + validator | Map evidence, do not redefine criteria | EXISTING |
| Safety review | GENESIS G1 | Consume project signoff | EXISTING |
| Narrative/script review | GENESIS G2 | Map to NAR-022 only after canonical contract recovery | PARTIAL |
| Visual direction/model-sheet consistency | GENESIS G3; AAPS I74/I75 constraints | Cross-cycle mapping and identity/style regression remain to be verified | PARTIAL |
| Audio/music/licensing checks | GENESIS G4 | Consume evidence; technical audio QA coverage needs separate source audit | PARTIAL |
| Animatic/timing review | GENESIS G5 | Reuse project acceptance; map C14 contract after source reconciliation | PARTIAL |
| Final render/export and subtitles | GENESIS G6 | Existing project checklist; automated media probes not verified in this scope | PARTIAL |
| Release provenance/checksums/acceptance bundle | GENESIS G7 | Consume immutable release evidence | EXISTING |
| Evidence integrity / audit proofs | POLYMATH OS | Adapter candidate; preserve verified/failed/skipped distinctions | REUSE CANDIDATE |
| Consent-aware human notification/approval transport | SINGULYAR | Reuse adapter contract for notifications and consent workflows | REUSE CANDIDATE |
| Cross-cycle regression and change-impact propagation | No verified owner located in inspected files | Define as AAPS gap only after cycle contracts and ownership are reconciled | GAP — UNVERIFIED |
| Automated visual similarity / character identity scoring | No verified owner located in inspected files | Do not implement yet; audit I74/I75 and existing visual tools first | GAP — UNVERIFIED |
| Automated motion/audio perceptual QA | No verified owner located in inspected files | Audit MO-013/AU-015 and donor tools before design | GAP — UNVERIFIED |
| Unified cross-project quality dashboard | No verified owner located in inspected files | AAPS aggregation candidate, not a new verdict engine | GAP — UNVERIFIED |

## Architecture decision proposed

- **GENESIS remains owner** of project-specific G0–G7 criteria, evidence and human signoff.
- **POLYMATH OS remains owner** of its audit engine and evidence ledger.
- **SINGULYAR remains owner** of human communication/consent transport.
- **AAPS owns only** cross-system capability mapping, dependency-aware impact analysis, quality coverage aggregation and routing to the authoritative owner.
- AAPS must retain source verdict, verifier, source ref, evidence fingerprint, timestamp and signoff as separate fields.
- `PASS` from a technical validator must never be promoted to human acceptance.
- `SKIPPED`, `UNAVAILABLE` and `INCONCLUSIVE` must not be coerced to PASS.
- No production execution, donor database writes, or canonical-cycle promotion is authorized by this audit.

## Immediate implementation sequence

1. Freeze this coverage baseline as evidence-labelled, not canonical.
2. Add a read-only GENESIS QA observation contract only after clean-checkout tests of the existing adapter.
3. Design a lossless evidence envelope that references donor evidence rather than copying or rewriting it.
4. Add cross-cycle impact mapping only when canonical cycle contracts are available.
5. Audit visual, motion and audio QA donors before proposing any new evaluator.

## Limitations

This pass inspected the exact files listed above. It did not execute GENESIS or POLYMATH test suites, inspect every visual/motion/audio tool, establish licenses for code reuse, or verify every claim in the full AAPS research corpus. Therefore all proposed gaps remain **UNVERIFIED**, not proof of absence.
