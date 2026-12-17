# AAPS-MI-013 — SINGULYAR Composition Engine Source Assessment

**Date:** 2026-12-17  
**Evidence class:** HISTORICAL (source and immutable blob verified)  
**AAPS authority:** Not established; this is not an AAPS C12 specification  
**Repository/ref:** `rtynbirf/singulyar` / `rumu`

## 1. Exact source recovered

The earlier 404 was caused by the path-resolution route used by the first fetch attempt, not by the file being absent. A recursive Git tree query for ref `rumu` exposed the exact path and blob.

| Field | Value |
|---|---|
| Path | `БИБЛИОТЕКИ/кристалл/composition.mjs` |
| Blob SHA | `93060a6bad4834e029cb71f6a3e12272521fd79e` |
| Size | 17,585 bytes |
| Ref | `rumu` |
| Version in source | `singulyar-composition` 0.1.0 |
| Source header | `КРИСТАЛЛ — КОМПОЗИЦИЯ, v0.1.0 (надстройка, НЕ нормативная)` |

[Open exact source at SINGULYAR/rumu](https://github.com/rtynbirf/singulyar/blob/rumu/%D0%91%D0%98%D0%91%D0%9B%D0%98%D0%9E%D0%A2%D0%95%D0%9A%D0%98/%D0%BA%D1%80%D0%B8%D1%81%D1%82%D0%B0%D0%BB%D0%BB/composition.mjs).

## 2. What the code actually implements

The module exports:
- `COMPOSITION` name/version;
- `объявиПримитив`, `реестр`, `примитив`, `сбросьРеестр`;
- `намерения`, `объявиНамерение`;
- `compose`;
- `validate`;
- `просвет`.

Observed design:
- an in-memory Map-based registry of primitives, each with required capabilities, provided outputs, representations, transports, permissions and intent extensions;
- a small human-intent dictionary plus extension map;
- composition of an intent into a `space.manifest`;
- visible missing primitives/capability fallback;
- human choice precedence for primitive selection and exclusions;
- temporary memory by default; persistent memory only when explicitly selected by the human;
- manifest state remains `предложено` rather than an execution command;
- structural validation of the generated manifest.

## 3. Explicit boundaries from source

The file header expressly states:
- this is a design protocol for composing an environment, not runtime execution;
- the machine proposes options; the human decides whether the environment is to live;
- the Crystal core files/schema are not modified;
- the extension is not included in `ЯДРО_SHA256SUMS`;
- the source is a non-normative extension.

The implementation itself is in-memory and returns a proposed manifest. It does not dispatch tools, create persistent storage, perform transport, execute capabilities, or implement an AAPS production cycle.

## 4. Related evidence discovered in the same tree

| Artifact | Blob SHA | Why relevant |
|---|---|---|
| `БИБЛИОТЕКИ/рантайм-намерений/schemas/capability.schema.json` | `289f6affd40ff9cfc49598c18c62612033903ee6` | Capability contract fields: capability_id, operation, adapter_id, risk_ceiling, offline, idempotent, local_only, priority |
| `ИНСТРУМЕНТЫ/test_composition.mjs` | `879308f9e856f3abd7c89c96b9d4e8e8716a18d5` | Node test suite covering registry, intent composition, fallback, memory choice, human authority and extension |
| `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/09_ARCHITECTURE_BLUEPRINT_RU.md` | `0f29b1639bc9a9a3b9a98e327b432b4139bdd940` | Layout-first architecture blueprint |
| `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/10_SOURCE_TRUST_AND_UNKNOWN_RU.md` | `4adc56dc8ba083ad481bca52a29458c5e4908875` | Source trust and unknown-handling principles |
| `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/reve_sdk_delivery/03_TZ_IMPLEMENTATION.md` | `1bb94b3337e44a9a92220950f233f80fccb993e2` | Implementation requirements for the separate Reve/LADOM delivery |
| `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/reve_sdk_delivery/05_ACCEPTANCE_TESTS.md` | `7b06d72e4e8080eac202b759c8057b99bc26542a` | Acceptance checklist; explicitly distinguishes offline editor tests from API tests not run |

The capability schema is a separate artifact and must not be conflated with the `composition.mjs` primitive registry. The composition test source documents intended invariants but is not, by itself, evidence that the tests were executed successfully.

## 5. Relevance to AAPS

Potential reusable architectural ideas:
- declarative capability/primitive descriptions;
- composition rather than hard-coded service proliferation;
- explicit missing-capability reporting;
- human approval and permission boundaries;
- provenance/trace fields;
- separation between a proposed manifest and execution.

Potentially relevant to C12 Composition as an architectural pattern, but **not a recovered C12 contract**. No AAPS cycle ID, input/output schema, acceptance rule, owner mapping or dependency edge is declared by this SINGULYAR source.

## 6. Reuse decision

**Decision: reuse the ideas as a reference; do not copy the module into AAPS and do not call it production-ready.**

Before integration:
1. inspect Crystal core and its normative schemas;
2. inspect the full SINGULYAR capability registry/adapter runtime and consumers;
3. run the Node test suite in a controlled checkout and capture the actual result;
4. review edge cases in the current implementation (for example, duplicate primitive declarations overwrite by name; manifest construction and merge behavior need contract-level tests);
5. define a versioned adapter boundary owned by SINGULYAR;
6. map any AAPS use through a reviewed contract, not direct internal imports.

## 7. Corrected prior finding

The previous AAPS-MI-012 / MCR-REC-003 note said the `composition.mjs` path had not been resolved. That statement is superseded by this verified tree/blob discovery. The file exists on `rumu`; it was not missing. The earlier failed lookup was a retrieval/path encoding issue. Update the recovery ledger accordingly.

**Conclusion:** a real SINGULYAR composition design extension and related capability schema/tests have now been located. This is a valuable cross-system architectural lead, but it does not replace the missing original AAPS cycle specifications.


## 8. Historical introduction and ref continuity (verified 2026-12-17)

The exact composition blob was traced to the pre-reset SINGULYAR history:

- First located introduction: commit 02eafe398088f83a6e39c0e8c88fab5079615ccd, dated 2026-10-06 09:30:58 UTC, titled СВОД v1.37.0. Its diff adds composition.mjs as a new 221-line file and announces Composition Engine v0.1 plus space.schema 0.1.
- Parent commit 0dc4f93e133f325a1dc57fd82432ea9b00c11972 has a complete recursive tree of 729 entries; it contains none of composition.mjs, space.schema.json or test_composition.mjs.
- The introduction tree edc5b4b760a7e338098d95abe90ace8463b92338 is complete (736 entries) and contains composition.mjs at blob 93060a6bad4834e029cb71f6a3e12272521fd79e.
- The pre-reset rumu commit c590c6c9ff1ca8c2c1791df87f29238f701a5226 has complete tree 66c8873a7df82a1185cd453e3e40c9b71cd6a724 (2,287 entries), with the same blob SHA.
- The parentless clean-history commit 0803434013bf1286c222cdf5d05e6094b3c21d4b (2026-11-09 00:00:00 UTC) states that the live tree was copied bit-for-bit from the pre-reset tree. The current rumu tree retains the same composition blob.

The path-specific commit query against the pre-reset ref returns 02eafe… as the composition-file change. The parent-tree absence and file-addition diff bracket the first located introduction to СВОД v1.37.0. This is the first located introduction in the accessible repository history, not proof that no earlier copy existed outside that history.

The introduction commit is unsigned (GitHub verification reason: unsigned). Its release note and README report test_composition.mjs 12/12, but this audit did not execute the suite independently. Keep that test status as repository-reported.

### AAPS interpretation

This history establishes a dated SINGULYAR capability and continuity of the exact source blob through the rumu history reset. It does not establish AAPS ownership, a C12 contract, or a runtime consumer. The AAPS C12 recovery dossier therefore keeps Crystal as a HISTORICAL reuse candidate and the C12 contract fields UNKNOWN.
