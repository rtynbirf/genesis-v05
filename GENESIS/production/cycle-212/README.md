# GENESIS production cycle — 212-step execution engine

This package adds a real, evidence-backed execution layer for source steps 1–212.

## Contract

- The numbered source file is the source of truth for exact step titles.
- `engine.py validate` refuses to proceed if any source ID from 1 through 212 is missing.
- `engine.py plan` builds a queue and reports readiness from persisted dependency states.
- Tasks in the same stage are parallelizable; each stage's first task waits for the prior stage's final task. Add reviewed finer-grained dependencies in the dependency overlay before enabling production execution.
- A step is never marked DONE by planning, prompting, or creating a placeholder.
- `accept` requires a real evidence file. Human approval gates additionally require JSON with `{"decision":"APPROVED","approved_by":"..."}`.
- Evidence is SHA-256 hashed and appended to an event log in the state file.
- No worker adapter is fabricated: content-generation, rendering, audio, and publishing workers must be connected and tested before those operations can execute.

## Run

```bash
python3 engine.py --source /path/to/ПРОИЗВОДСТВО(2).txt validate
python3 engine.py --source /path/to/ПРОИЗВОДСТВО(2).txt plan
python3 engine.py --source /path/to/ПРОИЗВОДСТВО(2).txt --state state/run.json accept --step 1 --evidence artifacts/step-001-evidence.json
```

The original numbered source file is intentionally not duplicated or rewritten by this package. Keep it under version control as a separate source artifact and record its SHA-256 in the project provenance.
