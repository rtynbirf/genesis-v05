# URA — Unified Relation API v0.2

URA is an event-recorded relation service for web sources, active processes, context, evidence, and cross-system adapters.

## Run

```bash
cd URA
python -m venv .venv
. .venv/bin/activate
pip install -e .
export DATABASE_URL='postgresql+asyncpg://ura:ura@localhost:5432/ura'
uvicorn ura.main:app --reload
```

OpenAPI: `/docs`; health: `/health`.

## Tests

```bash
cd URA
pip install -e ".[test]"
pytest -q
```

GitHub Actions runs this test suite for changes under `URA/`.

## Endpoints

- `POST /v1/weights/ingest`: fetch a public HTTP(S) document and store its content hash and provenance.
- `GET /v1/weights/search?q=...`: search ingested documents.
- `POST /v1/nodes`, `POST /v1/relations`: create graph elements.
- `POST /v1/relations/query`: traverse relations around a node.
- `GET /v1/graph/{node_id}`: graph neighborhood.
- `POST /v1/activation/register`: register an active process/event.
- `WS /v1/activation/stream`: receive live process and graph events.
- `POST /v1/evidence/verify`: verify a stored document against its SHA-256.
- `POST /v1/causality/test`: record a causal test; it does not claim causality without an intervention result.
- `GET /v1/graph/{node_id}/history`: append-only event history.

## Integrity rules

- Contradictory relations are retained; URA never silently selects a winner.
- Unknown confidence remains null; it is not fabricated.
- Every mutation emits an append-only event.
- A content hash proves byte identity after retrieval, not publisher identity or truth.
- URL ingestion accepts public HTTP(S) hosts only and applies response-size and timeout limits.
- WebSocket delivery is process-local in this first service version. Use a shared broker (e.g. Redis/NATS) before multi-worker deployment.
- System adapters are contract boundaries, not claims that GENESIS, SINGULYAR, AAPS, or PROTOHUMAN are already connected.

## Environment

- `DATABASE_URL` — PostgreSQL async SQLAlchemy URL.
- `URA_MAX_DOCUMENT_BYTES` — maximum fetched body size (default 2 MiB).
- `URA_FETCH_TIMEOUT_SECONDS` — outbound fetch timeout (default 12).
