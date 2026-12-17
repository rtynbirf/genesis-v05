# AAPS-MI-012 — SINGULYAR rumu / Crystal Composition & LADOM Capability Assessment

**Date:** 2026-12-17  
**Status:** SOURCE-VERIFIED HISTORICAL IMPLEMENTATIONS; NOT AN AAPS CYCLE SPECIFICATION  
**Repository:** `rtynbirf/singulyar`  
**Ref:** `rumu`

## 1. Verified composition module

| Field | Value |
|---|---|
| Path | `БИБЛИОТЕКИ/кристалл/composition.mjs` |
| Blob SHA | `93060a6bad4834e029cb71f6a3e12272521fd79e` |
| Adjacent README | `БИБЛИОТЕКИ/кристалл/README.md`, SHA `5905f5e34138435d9ae7e3d3e9a34746059025ad` |
| Schema draft | `БИБЛИОТЕКИ/кристалл/space.schema.json`, SHA `2bf7f228ea130ba889e84949cccc5e6884c28ceb` |
| Test source | `ИНСТРУМЕНТЫ/test_composition.mjs`, SHA `879308f9e856f3abd7c89c96b9d4e8e8716a18d5` |
| Evidence class | HISTORICAL |
| AAPS canonicality | Not established |

Exact source: [composition.mjs on SINGULYAR/rumu](https://github.com/rtynbirf/singulyar/blob/rumu/%D0%91%D0%98%D0%91%D0%9B%D0%98%D0%9E%D0%A2%D0%95%D0%9A%D0%98/%D0%BA%D1%80%D0%B8%D1%81%D1%82%D0%B0%D0%BB%D0%BB/composition.mjs).

The recursive tree for ref `rumu` was retrieved successfully: tree SHA `301bd8fc5ee1cc10833603d0bb88280fac4c43d9`, 3,261 entries, `truncated=false`. The exact path and blob are present in that tree. The earlier UNKNOWN status was a path-resolution error, not evidence of absence.

## 2. Observed composition mechanism

The module identifies itself as `singulyar-composition` version `0.1.0` and explicitly labels itself a non-normative overlay. It provides:
- a primitive/capability registry with declared requirements, contributions, representations, transports, permissions and supported intent extensions;
- a human-intent vocabulary and explicit intent extension mechanism;
- a `compose()` operation that proposes one or more environment manifests;
- capability checks and explicit missing-primitive reporting;
- visible fallback rather than silent substitution;
- retention selection where persistent memory requires an explicit human choice;
- a structural manifest validator;
- an emergence report (`просвет()`) for registered primitive and intent counts.

The generated `space.manifest` carries participants, intent, selected primitives, missing primitives, extensions, representations, transports, permissions, memory policy, fallback/reason, revision and the state `предложено`. The source comments state that the machine proposes; the human decides whether the environment is adopted.

## 3. Normative boundary and limitations

The adjacent Crystal README distinguishes the normative core trio:
- `crystal-core.mjs`;
- `journal.mjs`;
- `semantic-event.schema.json`.

It explicitly classifies `composition.mjs`, `space.schema.json`, `bridges.mjs` and `крипта.mjs` as non-normative overlays/consumers that may change without modifying the core. The source itself says the core files were not changed and the composition overlay is not included in `ЯДРО_SHA256SUMS.txt`.

The README records these limitations:
- no environment runtime executor exists in `composition.mjs`; it is a design/composition protocol only;
- the intent vocabulary is local rather than a shared home-wide vocabulary;
- `space.schema.json` is a draft and is not validated using a JSON Schema library; validation in the module is structural and dependency-free.

Therefore, the module is a real composition mechanism, but not a production runtime or a complete universal capability platform.

## 4. Tests and evidence quality

The repository contains `ИНСТРУМЕНТЫ/test_composition.mjs`. Its source defines 12 Node test cases for:
1. engine name/version and zero dependencies;
2. primitive registry declaration and lookup;
3. conversation intent composition;
4. karaoke as a composition of primitives;
5. multiple intents producing distinct manifests;
6. persistent memory only by explicit human choice;
7. visible fallback when network capability is absent;
8. refusal of unknown intent;
9. human prohibition overriding the intent vocabulary;
10. new primitive extension without modifying the engine;
11. explicit reporting of missing primitives;
12. emergence counters.

The Crystal README reports `test_composition.mjs 12/12`. This assessment has inspected the README and test source but has **not independently executed** Node tests. Thus 12/12 is repository-reported evidence, not a fresh PASS from this audit.

## 5. Separate verified artifact: LADOM composition studio

| Field | Value |
|---|---|
| Path | `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/reve_sdk_delivery/ladom-composition-studio.html` |
| Blob SHA | `be21a670aff295d8376705b5f707b23dc7ccaf79` |
| Evidence class | HISTORICAL |

Exact source: [LADOM composition studio on SINGULYAR/rumu](https://github.com/rtynbirf/singulyar/blob/rumu/%D0%94%D0%9E%D0%9A%D0%A3%D0%9C%D0%95%D0%9D%D0%A2%D0%AB/%D0%A2%D0%A0%D0%95%D0%9A%D0%98/LADOM_SINGULAR/reve_sdk_delivery/ladom-composition-studio.html).

The retrieved HTML is a local browser prototype with a square composition canvas, movable/resizable regions, region labels/prompts, normalized bounding boxes, JSON import/export and local project state. It explicitly says its API is not connected, the JSON is not guaranteed to match the Reve SDK wire format, it does not send data to a network, and it does not generate images.

## 6. Reuse assessment for AAPS

The Crystal composition module is a stronger architectural reuse candidate than the standalone LADOM UI because it expresses a general mechanism:
- compose capabilities from declared primitives;
- make requirements and permissions explicit;
- preserve human decision authority;
- expose missing capabilities and fallback;
- avoid changing the normative core for each new environment.

However, no evidence currently establishes a direct mapping to AAPS C12, or proves that SINGULYAR owns the canonical AAPS composition contract. The two artifacts also solve different layers: `composition.mjs` is a composition protocol, while LADOM is a local spatial editor. They should not be collapsed into one component.

**Decision:** preserve both as HISTORICAL evidence; do not duplicate either; do not integrate into AAPS production yet. First establish:
1. intended owner and consumer graph inside SINGULYAR;
2. complete contract and versioning rules for `space.manifest`;
3. how the primitive registry is populated and persisted in real use;
4. how human approval transitions a proposed manifest into an adopted/runtime environment;
5. whether any maintained runtime or shared intent vocabulary exists elsewhere;
6. exact mapping (if any) to C12's inputs/outputs and acceptance rules.


## 7. Consumer trace (bounded)

The recursive `rumu` tree contains a candidate UI bridge at `ДОКУМЕНТЫ/ЕДИНОЕ_ОКНО/EMERGENT/integrations/intent-composition-panel.js` (blob SHA `2c1a5e5108b94fd5c9fc6117a4578068f7b268ff`). Its source is a proposal that adds suggested navigation links to existing SINGULYAR doors. It explicitly says it adds to Ariadne's existing result, does not replace the intent mechanism, performs no network/storage/send action, and should only be added after regression testing on a pinned commit. It contains no import of `composition.mjs` and does not call `compose()`.

This confirms a design-level connection between intent and composition suggestions, but **does not establish a runtime consumer of the Crystal Composition Engine**. A broader import/call-site audit across all repository branches and historical revisions remains open.

## 8. Next targeted work

1. Inspect `БИБЛИОТЕКИ/кристалл/README.md`, core, journal, bridges and schema together to preserve the normative/non-normative boundary.
2. Trace consumers and tests on the `rumu` tree; do not rely on default-branch code search for this non-default ref.
3. Inspect the old `rumu` tree/commit and relevant file history to establish chronology and supersession.
4. Compare the mechanism with the recovered C12 statements in REC-002 without promoting either source.
5. Produce a source-labelled C12 dossier only after the remaining cycle-specific evidence is gathered.

**Conclusion:** a real SINGULYAR composition mechanism has now been verified. It materially advances reuse-first discovery, but it does not replace the missing canonical AAPS MCR or the original C12 specification.


## 9. Git provenance and chronology (expanded 2026-12-17)

The exact composition.mjs blob was traced through the pre-reset history, not only the current rumu ref:

| Evidence | Immutable identity | Observation |
|---|---|---|
| First located composition-introduction commit | 02eafe398088f83a6e39c0e8c88fab5079615ccd (2026-10-06 09:30:58 UTC) | Commit title is СВОД v1.37.0 and explicitly announces Composition Engine v0.1 and space.schema 0.1. Its diff adds composition.mjs as a new 221-line file. |
| Parent of introduction commit | 0dc4f93e133f325a1dc57fd82432ea9b00c11972 | Its complete recursive tree has 729 entries and contains none of composition.mjs, space.schema.json or test_composition.mjs. This brackets the introduction to the following commit. |
| Introduction tree | edc5b4b760a7e338098d95abe90ace8463b92338 | Complete recursive tree (truncated=false, 736 entries); composition.mjs blob is 93060a6bad4834e029cb71f6a3e12272521fd79e. |
| Pre-reset rumu snapshot | Commit c590c6c9ff1ca8c2c1791df87f29238f701a5226, tree 66c8873a7df82a1185cd453e3e40c9b71cd6a724 | Recursive tree has 2,287 entries and contains the exact same composition blob SHA. |
| Reset commit | 0803434013bf1286c222cdf5d05e6094b3c21d4b (2026-11-09 00:00:00 UTC) | Parentless clean-history commit says the live tree was copied bit-for-bit from tree 66c887…; the current rumu tree retains the same composition blob. |

The path-specific commit query against the pre-reset commit returns 02eafe… as the composition-file change. Together with the parent-tree comparison and the addition diff, this establishes the first located introduction in the accessible pre-reset history as the 2026-10-06 СВОД v1.37.0 commit. It does not prove that no earlier copy existed outside the queried repository history.

The introduction commit message and README explicitly describe the composition module as an overlay and report test_composition.mjs 12/12. The source diff itself is unsigned (verification.reason=unsigned); commit authorship metadata is recorded by GitHub but is not a cryptographic signature. The 12/12 remains repository-reported, not independently rerun by this recovery operation.

### Interpretation for AAPS

This gives the Crystal composition mechanism a firm HISTORICAL provenance anchor and a source chronology. It does not make it an AAPS C12 source. The SINGULYAR commit describes a primitive registry, human-intent vocabulary and proposed Space Manifest; the recovered AAPS C12 statement describes a Composition Blueprint before visual embodiment. No source found so far defines a direct schema mapping, ownership transfer, or C12 consumer relationship. Keep the candidate as ecosystem reuse evidence only; C12 remains CHAT-RECOVERED / incomplete pending its own original contract.
