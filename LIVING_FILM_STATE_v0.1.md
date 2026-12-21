# Living Film State v0.1

This module is a deterministic **projection**, not a new persistence layer.

The existing Run Manifest / Runtime remains the owner of run identity, execution,
artifact records, and durable evidence. A caller passes its ordered event records
to `LivingFilmState.replay(...)`; the projection reconstructs current entity state.

## Event contract

- `film.intent`: root statement of the creative intent.
- `entity.created`: creates an entity with immutable `identity` and initial
  mutable `state`; it must cite a causal parent.
- `entity.transitioned`: changes only `state`, carries `expected_revision`,
  `state_patch`, `changed_domains`, and must descend from the entity's latest event.

Every event carries a sequence, unique event ID, causal parent IDs, predecessor
SHA-256, and canonical event SHA-256. Exact duplicate replay is idempotent;
conflicting IDs, stale revisions, missing parents, identity mutation, and
hash-chain mismatches fail closed.

## Deliberate limits

- No database, file journal, second Run Manifest, worker scheduler, or DAG engine.
- No automatic semantic judgement of whether a character change is artistically
  valid; the event's causal evidence and changed domains are explicit inputs.
- Hash chaining proves tamper evidence relative to the supplied history, not
  authorship, truth, rights, or artistic quality.
- The model is not yet wired into media workers. That integration is a separate
  acceptance step and must reuse the existing Runtime and Run Manifest.

Run tests with:

```bash
python3 -m unittest -v test_living_film_state_v01
```
