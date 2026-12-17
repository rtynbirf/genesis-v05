# GENESIS project adapter (read-only)

This adapter reads the existing `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`
manifest. GENESIS remains the owner of its episodes, assets, production gates,
and acceptance records. AAPS receives a normalized view only.

## Contract

- Upstream source: `rtynbirf/genesis-v05`
- File: `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`
- Pinned Git blob SHA: `6dde1ad9ed1020e8a4b739859092e610586bef7a`
- Adapter version: `0.1.0`
- Access: read-only; no writes, status transitions, sign-offs, or production dispatch.

A source SHA mismatch fails closed. Update the pin only after reviewing the upstream
diff and recording a new compatibility check.

## Run

From the repository root:

```bash
python AAPS/integrations/genesis_project/adapter.py --repo-root .
```

The JSON projection reports each product's G0–G7 state, the sign-off field
separately, and evidence-file existence, size, and SHA-256. It does not infer
release readiness or semantic quality from file presence.
