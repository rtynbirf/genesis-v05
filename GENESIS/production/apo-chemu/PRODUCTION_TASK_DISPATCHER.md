# Production Task Dispatcher

`production_task_dispatcher.py` converts the first unmet G0–G7 gate for each episode into a deterministic, typed task packet.

## Run locally

```bash
cd GENESIS/production/apo-chemu
python3 -m unittest discover -s tests -v
python3 production_task_dispatcher.py
```

Outputs:
- `production_tasks.json` — machine-readable task packets;
- `production_tasks.md` — coordinator/agent handoff summary.

## Automation

`.github/workflows/apo-chemu-task-dispatch.yml` runs daily at 06:23 UTC, on relevant pipeline/code changes, and via manual dispatch. The workflow tests the dispatcher and uploads both reports as a 30-day Actions artifact.

## Safety boundary

- Read-only with respect to the production registry and media assets.
- Never changes gate status, writes a human sign-off, merges PRs, or publishes a release.
- Detects missing/empty/path-traversing evidence and fails closed.
- If an upstream gate note requires human sign-off and the sign-off is absent, it emits a `HUMAN_APPROVAL` task instead of silently authorizing downstream production.
- Generated tasks are recommendations/handoffs. Actual execution by external agents requires a separately authorized agent runtime and credentials; this workflow does not pretend to invoke agents.
