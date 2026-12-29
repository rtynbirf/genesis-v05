# GENESIS evaluator attestation v0.1

## Purpose

The quality worker can operate in two explicit modes:

- **Untrusted/development mode:** no trusted keys configured. Artifact bytes and evidence bytes are content-verified, while evaluator identity and producer provenance remain declared claims.
- **Trusted mode:** pass a deployment-managed mapping of `key_id -> bytes` to `QualityEvidenceWorker(store, trusted_evaluator_keys=...)`. The worker then requires and verifies `inputs["evaluator_attestation"]`.

## Attestation contract

`sign_attestation` binds all of the following into canonical JSON and an HMAC-SHA256:

- evaluator ID and evaluator version;
- SHA-256 of the exact master artifact;
- sorted SHA-256 digests of the evidence files;
- schema version and key ID.

The worker independently hashes the stored master and evidence files before verifying the attestation. A valid attestation cannot be replayed for a different master, evaluator version, or evidence set.

## Key handling

- Generate at least 32 random secret bytes using the deployment's secret manager or OS cryptographic RNG.
- Inject the same secret into the evaluator signer and GENESIS verifier through secret management.
- Keep secrets out of Git, logs, manifests, test fixtures, and generated reports.
- Use distinct keys per environment and evaluator trust domain.
- Rotate by introducing a new key ID, deploying it to verifiers, switching signers, then removing the old key after the transition window.
- Restrict write access to the trusted-key configuration. Anyone who can replace a trusted key can impersonate that evaluator.

## Security boundary

HMAC authenticates possession of a shared secret. It is **not** a public-key signature, remote attestation, proof of a particular executable, or proof that the evaluator's scoring method is correct. A compromised evaluator or leaked key can produce valid attestations. For deployments needing independently verifiable signatures without sharing secrets, the next evolution should use an asymmetric signature scheme and a managed public-key trust registry.

## Runtime example

```python
worker = QualityEvidenceWorker(
    store,
    trusted_evaluator_keys={
        "visual-qa-prod-2026-01": secret_manager.get_bytes("genesis/visual-qa/hmac"),
    },
)
```

The evaluator creates an envelope with `sign_attestation(...)` after computing the evidence files and their SHA-256 digests. Pass that envelope as `evaluator_attestation` alongside the quality inputs. If trusted keys are configured, missing, malformed, unknown-key, altered, or mismatched attestations fail closed.

## Validation

Run:

```bash
python -m unittest -v test_evaluator_attestation_v01.py
python -m unittest -v test_genesis_pipeline_v07.py
```
