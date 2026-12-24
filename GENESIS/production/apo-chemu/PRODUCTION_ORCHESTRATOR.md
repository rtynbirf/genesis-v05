# Production DAG dispatcher — fail-closed recovery

This mechanism validates and executes a declared DAG. It does not create episode
content, call media providers, change G0–G7, create human sign-off, or authorize
a release. The project-wide production pause remains authoritative.

## Execution contract

- Tasks use explicit argv arrays; shell interpretation is disabled.
- Worker stdout/stderr are discarded, not copied into the run ledger; do not put
  credentials in plan arguments. Workers receive credentials only through the
  inherited process environment and must write redacted evidence artifacts.
- The DAG is validated before execution and scheduled with deterministic
  topological ordering.
- Every declared output must be a non-empty file inside the workspace. Its
  SHA-256 and byte size are recorded, then re-checked before any successful
  node is reused on resume.
- If a successful output is missing, resized, or hash-changed, its node becomes
  UNKNOWN; successful downstream nodes are also invalidated. No stale result is reused.
- The run ledger binds to the exact canonical plan SHA-256. A changed plan
  cannot silently reuse the prior ledger.
- A POSIX advisory lock serializes controllers sharing one local state file;
  state is reloaded only after the lock is acquired.
- State replacement is atomic and fsyncs both the state file and parent
  directory.
- A task persisted as RUNNING when the controller restarts becomes UNKNOWN.
  UNKNOWN is terminal and blocks dependants; it is never automatically retried.
- A timed-out task is also UNKNOWN because it may have performed side effects
  before termination.
- On resume, every previously SUCCEEDED task's persisted output list, path confinement, byte size and SHA-256 are revalidated. Missing, changed, malformed or plan-mismatched artifact evidence moves the task to UNKNOWN; dependants cannot consume stale success.
- FAILED, BLOCKED, and UNKNOWN are terminal in the existing run ledger.
  A new attempt requires a separately reviewed recovery decision and a new
  run identity; this dispatcher does not infer that retry is safe.
- Execution requires project_status=ACTIVE, operational_freeze.status=INACTIVE,
  and every product to have release_authorization=AUTHORIZED. Missing or unknown
  state fails closed; changing only one flag cannot lift the project-wide pause.
  Plan-only validation remains available while paused.

## Commands

    python3 GENESIS/production/apo-chemu/production_orchestrator.py PLAN.json --plan-only
    python3 GENESIS/production/apo-chemu/production_orchestrator.py PLAN.json

The default run ledger is .genesis/run.json under the selected workspace.
