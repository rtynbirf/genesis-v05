# AAPS-MI-019 — SINGULYAR Human Review Draft Adapter

**Date:** 2026-12-18  
**Status:** IMPLEMENTED / CI VERIFICATION PENDING  
**Donor:** `rtynbirf/singulyar@rumu` — `ПАКЕТ_v0.1`  
**Scope:** deterministic local mapping only

## 1. Implementation

Added `AAPS/integrations/singulyar/human_review_adapter.py` and focused unit tests. The mapper converts the explicit `aaps.review-event.v0.1` input into the donor's `singulyar.object.v0.1` envelope.

Mapped fields:
- AAPS event ID → stable `id` (`aaps-review:<event_id>`);
- AAPS sender/recipient → SINGULYAR sender/recipient;
- title and summary → text payload;
- review state, source reference and evidence references → namespaced `payload.aaps_review`;
- AAPS timestamp → normalized UTC `createdAt`;
- initial delivery state → `draft`.

## 2. Safety invariants

- No `consent` field is created or inferred.
- No send/probe/prepare/status/cancel operation exists in this adapter.
- `PASS` remains an observed review state, never human approval.
- Delivery starts at `draft`; it is not reported as queued, accepted, delivered or read.
- Evidence references are carried as references and are not asserted to be verified.
- No donor repository or production data is modified.

## 3. Donor compatibility

The mapping follows the recovered `singulyar.object.v0.1` schema: required envelope keys `schema/id/kind/createdAt/sender/recipient/payload/delivery`, `kind=text`, and the donor's `delivery.state=draft`. Consent is optional in the donor schema and intentionally omitted until a separately reviewed, explicit human-consent flow exists.

This is a domain mapping proposal, not an owner-approved live adapter. It does not claim cryptographic security, durable consent, transport availability, or production readiness.

## 4. Tests

Nine unit tests cover valid mapping, UTC normalization, missing consent, PASS-vs-approval separation, schema rejection, missing recipient, timezone-naive timestamps, invalid review state, malformed evidence and deterministic output. CI has a dedicated discovery step for this integration.

## 5. Next gates

1. Run corrected GitHub Actions on this commit.
2. Add a formal AAPS review-event JSON Schema and validate compatibility against the pinned donor schema.
3. Obtain SINGULYAR owner approval for the mapping and adapter version.
4. Design explicit per-object consent UX and persistence outside this mapper.
5. Security-review transport implementation before any live send.

**Decision:** keep this adapter local and draft-only. No communication is sent.
