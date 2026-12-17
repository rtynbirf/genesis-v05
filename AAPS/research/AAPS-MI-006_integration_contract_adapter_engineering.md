# AAPS-MI-006 — Integration Contract & Adapter Engineering

**Date:** 2026-12-17  
**Status:** FIRST READ-ONLY GENESIS ADAPTER IMPLEMENTED; TESTS WRITTEN, NOT EXECUTED HERE  
**Canonical workspace:** `rtynbirf/genesis-v05/AAPS/`

## 1. Scope and evidence

This wave moves from ecosystem discovery to the first concrete integration artifact. Source inspection was performed against:
- `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json` (source blob: `6dde1ad9ed1020e8a4b739859092e610586bef7a`);
- `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE_README.md` (source blob: `3f823b073006f6a5bf7df7957d6078ab5f32ef94`);
- `GENESIS/production/apo-chemu/validate_pipeline.py` (source blob: `aadb8bf24338517c4c323e53755698324528fc7`);
- COMMONS `specs/SPEC-0011-taskgraph.md` (source blob: `da515cbcdaf3a140611d5ca36c63ffeb13f6b4b8`);
- COMMONS `taskgraph/graph.py` and `taskgraph/schedule.py`.

The GENESIS pipeline is schema `genesis-production-pipeline`, version `1.5`; it stores products and eight gates G0–G7. Each gate carries status, evidence, optional date/performer/signoff/note. GENESIS validator checks evidence existence, status vocabulary, gate order and required series-specific artifacts. PASS and human signoff are separate concepts; `signoff: null` explicitly means no human acceptance has been recorded.

COMMONS SPEC-0011 exposes a pure task-graph library. The documented entry points include `TaskGraph`, `dep`, `sweep`, and `makespan`; cycles are not accepted by DAG sweep, and the library explicitly does not write run history. The integration must therefore treat taskgraph as a planner, not an execution or approval service.

## 2. First artifact: GENESIS read-only observation adapter

Implementation:
- `AAPS/integrations/genesis/read_only_adapter.py`
- `AAPS/integrations/genesis/test_read_only_adapter.py`

The adapter:
1. accepts the existing GENESIS pipeline JSON;
2. rejects unsupported root schemas, missing products/gates, invalid statuses and malformed evidence references;
3. emits a stable `aaps.genesis-observation` document at schema version `0.1.0`;
4. preserves source product IDs, titles, TZ codes, all G0–G7 states, evidence references, reporter, notes and human signoff;
5. stamps the source locator supplied by the caller;
6. explicitly labels itself read-only and declares that evidence paths have not been independently verified.

It does not:
- write to GENESIS;
- resolve evidence paths or claim files exist;
- change statuses;
- infer human approval from PASS;
- trigger validators, renders, uploads or release;
- connect to a live runner.

Run locally from the adapter directory:
```bash
python3 -m unittest -v
python3 read_only_adapter.py ../../../GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json --source-ref <commit-sha> --output observation.json
```
The relative path in the example assumes execution from `AAPS/integrations/genesis/`; adjust only the path, not the source file.

## 3. Mapping contract

| GENESIS source | AAPS observation | Mapping rule |
|---|---|---|
| `schema` | `source.schema` | Must equal `genesis-production-pipeline` |
| `version` | `source.version` | Preserve as source version |
| `updated` | `source.updated` | Preserve; not treated as fetch timestamp |
| `channel` | `source.channel` | Preserve |
| product object key | `product_id` | Stable source identity |
| `title` | `title` | Preserve |
| `tz_code` | `tz_code` | Preserve |
| gate key G0–G7 | `gate_id` | Emit in canonical order |
| `status` | `status` | Preserve exact source status |
| `date` | `date` | Optional, never synthesized |
| `who` | `reported_by` | Preserve as reported attribution |
| `evidence[]` | `evidence_refs[]` | Paths only; not proof of existence |
| `signoff` | `human_signoff` | Null remains null |
| `note` | `note` | Preserve |

## 4. COMMONS taskgraph adapter boundary

**Reuse candidate:** `rtynbirf/commons`, SPEC-0011, commit/blob references above.

AAPS must not copy or fork the solver. The proposed adapter should be a thin translation layer:
- AAPS cycle/artifact dependencies → `TaskGraph.add` and `TaskGraph.dep`;
- durations and edge weights → numeric values with declared units;
- `makespan` output → proposed schedule, early/late values, slack and critical path;
- source commit and input graph hash → provenance envelope.

Hard constraints:
- first integration is read-only and deterministic;
- pin an actual COMMONS commit before implementation (blob SHAs above are evidence locators, not a complete pinned repository commit);
- do not serialize Python object internals as a public contract;
- reject cycles for DAG scheduling and report them explicitly;
- do not invent duration estimates; unknown duration must remain unknown or be handled outside the solver;
- do not write COMMONS run history from AAPS;
- do not interpret a computed plan as authorization to execute;
- keep the generic graph solver single-owned by COMMONS.

The exact public adapter API remains pending a full package/import and versioning check in a cloned test environment.

## 5. Authority and safety boundaries

| Component | May observe | May calculate | May mutate production | May approve |
|---|---:|---:|---:|---:|
| GENESIS read-only adapter | Yes | Normalize only | No | No |
| COMMONS taskgraph | Plan input | Yes | No | No |
| AAPS planner | Approved snapshots | Propose | No | No |
| Domain validators | Domain artifacts | QC evidence | No | No |
| Human approver | Evidence | Decide | Only via separately authorized action | Yes |
| Authorized execution adapter | Approved request | Execute | Only within explicit scope | No |

A PASS in the GENESIS source is a source status, not proof of human signoff. An evidence path is a reference until checked against the repository. A successful adapter run proves normalization only, not production readiness.

## 6. Test plan and current verification state

Tests added:
- valid manifest normalization and preservation of null signoff;
- unknown status rejection;
- missing gate rejection;
- malformed evidence reference rejection.

**Verification state:** tests are authored but were not executed in this remote GitHub editing session. No claim is made that the adapter is runtime-verified. Before calling it usable, clone the repository, run the unit tests, run the adapter against the current pipeline manifest, inspect the output, and verify deterministic output across two runs.

## 7. Next engineering steps

1. Run adapter unit tests and current-manifest smoke test in a clean checkout.
2. Add path containment and optional evidence existence verification as a separate audit mode; never mix it with normalization.
3. Add a schema document for `aaps.genesis-observation/0.1.0`.
4. Pin COMMONS to a full commit SHA and build a thin adapter with contract tests.
5. Compare AAPS cycle IDs and GENESIS gate IDs without forcing them into the same namespace.
6. Only after read-only tests pass, design an explicit, human-approved execution request contract.

## 8. Decision requested for later review

This wave does not promote the adapter to production, alter GENESIS, or change any episode gate. The adapter is a reversible integration experiment and must remain opt-in until local tests pass and the owner reviews the output.
