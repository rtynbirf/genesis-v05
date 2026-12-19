# GENESIS Causal Event Graph Runtime

This is the executable container distribution of the GENESIS event-graph reference runtime.

Image: `ghcr.io/rtynbirf/genesis-runtime`

## Run

```sh
docker pull ghcr.io/rtynbirf/genesis-runtime:latest
docker run --rm ghcr.io/rtynbirf/genesis-runtime:latest --help
docker run --rm -v "$PWD/genesis-data:/var/lib/genesis" ghcr.io/rtynbirf/genesis-runtime:latest verify
```

Register a real production artifact (the file must already exist inside the container):

```sh
docker run --rm -v "$PWD:/work" -v "$PWD/genesis-data:/var/lib/genesis" ghcr.io/rtynbirf/genesis-runtime:latest register-artifact --id scene-v001 --path /work/scene.blend --kind animation-scene --event-id EVT-001
docker run --rm -v "$PWD:/work" -v "$PWD/genesis-data:/var/lib/genesis" ghcr.io/rtynbirf/genesis-runtime:latest verify-artifact --id scene-v001
```

Artifact verification re-hashes the actual bytes and fails if they changed. Registration does not mean approval or production acceptance.

Append an event from stdin:

```sh
cat event.json | docker run --rm -i -v "$PWD/genesis-data:/var/lib/genesis" ghcr.io/rtynbirf/genesis-runtime:latest append
```

Required event fields: `event_id`, `process_id`, `operator`, `subject`, `cause_or_trigger`, `context`. Optional fields include `inputs`, `outputs`, `evidence`, `uncertainty`, `actor_or_capability`, `verification_state`, `causal_parents`. Operators are the twelve GENESIS emergence operators.

## Integrity and limits

The runtime validates causal parent existence, duplicate IDs, operator/state values and cross-process TRANSMIT boundaries. The JSONL ledger is append-only at the application level and fsyncs each append. SHA-256 snapshots detect byte changes when compared with a separately retained digest; they are not signatures or external attestations.

**Storage contract:** one writer per ledger. Do not mount one writable ledger into concurrent replicas. This first OCI release is a working single-writer runtime, not a distributed database or multi-writer consensus service.

The container runs as non-root UID 10001. Persistent state belongs in the mounted `/var/lib/genesis` volume.

## Goal-specific dependency planning

The planner derives only the dependency closure needed for requested targets.
It detects cycles and missing dependencies, checks required capabilities and
resources, and returns deterministic parallel waves. Planning never claims
that execution has occurred.

Example `plan.json`:

```json
{
  "targets": ["delivery"],
  "available_capabilities": ["analysis", "design", "writing"],
  "available_resources": ["render-farm"],
  "operations": [
    {"id": "brief", "depends_on": [], "capabilities": ["analysis"]},
    {"id": "design", "depends_on": ["brief"], "capabilities": ["design"]},
    {"id": "story", "depends_on": ["brief"], "capabilities": ["writing"]},
    {"id": "scene", "depends_on": ["design", "story"], "resources": ["render-farm"]},
    {"id": "delivery", "depends_on": ["scene"]}
  ]
}
```

Run:

```sh
cat plan.json | docker run --rm -i ghcr.io/rtynbirf/genesis-runtime:latest plan
```

The result includes the target dependency closure, parallel waves, missing
capabilities/resources, a deterministic plan digest and explicit
`PLANNED_NOT_EXECUTED` states.
