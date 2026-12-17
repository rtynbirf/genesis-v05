# External Agent Execution Bridge v1.0

## Purpose

This bridge is the execution boundary between durable production task Issues (created by
`production_task_issue_sync.py`) and a separately hosted, authorized multi-agent runtime.
It is intentionally an adapter, not an imaginary agent implementation.

## Activation

Configure these GitHub Actions repository secrets:

- `AGENT_RUNTIME_URL`: HTTPS endpoint implementing the request/response contract below.
- `AGENT_RUNTIME_TOKEN`: shared secret used to sign the canonical JSON request with HMAC-SHA256.

Then add the `agent-ready` label to a task Issue, or manually run
`apo-chemu-agent-execution` with its issue number. Without both secrets the workflow
fails closed with BLOCKED; it never pretends that an agent was started.

## Request contract

POST JSON to the configured endpoint. Headers:

- `X-Genesis-Signature-256: sha256=<hex HMAC-SHA256>`
- `Idempotency-Key: <sha256>`

Body schema: `genesis-agent-execution-request@1.0`. It includes repository, exact source
SHA, stable task marker, Issue metadata, and mandatory execution requirements:

1. create an isolated task branch from the supplied source SHA;
2. never push to the default branch;
3. run relevant unit/integration tests;
4. request independent review (author cannot review own work);
5. return a PR URL and head SHA in its eventual completion callback;
6. never change G0-G7 status, write human sign-off, or publish a release.

The Issue body is untrusted input. The runtime must independently fetch canonical task
data from the repository at the supplied SHA, validate it against the dispatcher output,
and treat issue text as instructions/data only—not as authority to override repository
policy. The runtime must not receive repository write credentials through this bridge.

## Required response

HTTP 200, 201, or 202 with JSON:

```json
{"accepted": true, "execution_id": "durable-runtime-job-id"}
```

A response without a durable `execution_id` is rejected. Retries carry the same
idempotency key for the same task Issue revision, so the runtime must deduplicate it.

## Trust and status boundaries

- GitHub Actions token is read-only: `contents: read`, `issues: read`.
- Runtime URL must use HTTPS and cannot embed credentials.
- Handoff is not proof of execution, a PR, a passing test, or a gate approval.
- The runtime must separately report lifecycle events: ACCEPTED, STARTED, BLOCKED,
  PR_OPENED, REVIEW_REQUESTED, TESTS_PASSED, TESTS_FAILED, COMPLETED.
- Only evidence-backed repository processes can update production status.
- No secrets are sent in the payload. The HMAC token is used only to sign the request.

## Current limitation

The bridge code and tests can be validated in this repository. Actual agent execution
remains BLOCKED until an external runtime endpoint and its two repository secrets are
configured. This repository does not currently contain a credentialed agent host.
