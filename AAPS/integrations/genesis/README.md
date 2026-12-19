# AAPS ↔ GENESIS read-only integration

Snapshot contract: `aaps.genesis-integration-snapshot` v0.2.0.

## Observed inputs

- `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`: product/gate states and evidence references.
- Referenced production evidence files: existence, non-empty status and SHA-256 fingerprints.
- `PURPOSE_CHARTER_PROPOSAL.json`: validated by GENESIS PPIE (`DEV-PPIE-002`).
- `AUDIENCE_PROFILE_PROPOSAL.json`: validated by GENESIS ACIE (`DEV-ACIE-003`).

The WTIE proposal observation includes source artifact hashes, the explicit GENESIS decision state, validator status/findings, primary IDs, audience roles and the declared child-research authorization state.

## Status semantics

- `NOT_PROVIDED`: one or both proposal artifacts are absent.
- `NEEDS_HUMAN_REVIEW`: at least one validator reports a blocking condition.
- `NEEDS_RESEARCH`: validation identifies unresolved research gaps without a blocking schema/safeguard error.
- `READY_FOR_APPROVAL`: the validators found no blocking issue; this is **not** approval.

`PROPOSAL_NOT_APPROVED`, `requires_human_approval`, and `research_authorization` are preserved as explicit fields. AAPS does not infer human sign-off, grant child-research authorization, approve objectives, or change GENESIS state.

## Authority boundary

This adapter is read-only. GENESIS remains the owner of project state and approval gates. AAPS aggregates observations and evidence fingerprints only; it does not write to source artifacts or trigger production actions.

## Verification

The GitHub Actions workflow runs the WTIE and AAPS integration tests when `GENESIS/wtie/**`, the project proposal artifacts, or the integration adapter changes. The resulting JSON snapshot is validated against `aaps-genesis-integration-snapshot.schema.json` by its versioned contract.
