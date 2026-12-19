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

The planner accepts a goal-specific DAG. It does not impose a universal sequence.
Independent operations are grouped into deterministic parallel waves; unresolved
dependencies and cycles are rejected.

Example `plan.json`:

```json
{
  "plan_id": "scene-001",
  "goal": "produce a verified animated scene",
  "processes": [
    {"process_id": "storyboard", "requires": []},
    {"process_id": "assets", "requires": []},
    {"process_id": "layout", "requires": ["storyboard", "assets"]},
    {"process_id": "animation", "requires": ["layout"]},
    {"process_id": "review", "requires": ["animation"]}
  ]
}
```

Run:

```sh
cat plan.json | docker run --rm -i ghcr.io/rtynbirf/genesis-runtime:latest plan
```

The output contains topologically ordered execution waves. This is planning
output only: the CLI does not yet dispatch workers or claim that processes ran.
