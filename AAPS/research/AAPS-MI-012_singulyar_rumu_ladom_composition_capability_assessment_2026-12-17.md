# AAPS-MI-012 — SINGULYAR rumu / LADOM Composition Capability Assessment

**Date:** 2026-12-17  
**Status:** SOURCE-VERIFIED HISTORICAL PROTOTYPE; NOT AN AAPS CYCLE SPECIFICATION  
**Repository:** `rtynbirf/singulyar`  
**Ref:** `rumu`

## 1. Verified artifact

| Field | Value |
|---|---|
| Path | `ДОКУМЕНТЫ/ТРЕКИ/LADOM_SINGULAR/reve_sdk_delivery/ladom-composition-studio.html` |
| Blob SHA | `be21a670aff295d8376705b5f707b23dc7ccaf79` |
| Retrieval | GitHub repository contents API, ref `rumu` |
| Evidence class | HISTORICAL |
| AAPS canonicality | Not established |

The exact source is available at [LADOM composition studio on SINGULYAR/rumu](https://github.com/rtynbirf/singulyar/blob/rumu/%D0%94%D0%9E%D0%9A%D0%A3%D0%9C%D0%95%D0%9D%D0%A2%D0%AB/%D0%A2%D0%A0%D0%95%D0%9A%D0%98/LADOM_SINGULAR/reve_sdk_delivery/ladom-composition-studio.html).

## 2. Observed capabilities

The retrieved HTML source implements a local browser prototype with:
- square composition canvas;
- regions that can be added, selected, moved and resized;
- region labels and per-region prompt/instruction text;
- normalized region bounding boxes (`x`, `y`, `width`, `height`);
- project title and a `ladom.project.v1` local JSON structure;
- JSON import and export controls;
- keyboard-visible focus styling and status announcements.

The source itself labels the artifact as a local composition studio and states that its API is not connected.

## 3. Explicit limitations found in source

The retrieved source explicitly says:
- this is an autonomous/local prototype;
- API is not connected;
- its JSON is not guaranteed to match the Reve SDK wire format;
- it does not send data to the network;
- it does not generate images.

Therefore, this is not evidence of a production composition engine, a live Reve integration, a complete AAPS C12 contract, or an executable production capability.

## 4. Potential AAPS relevance (candidate only)

The verified prototype may provide a useful reference for a *spatial composition editor*:
- region-based composition representation;
- normalized geometry;
- human-authored region labels and instructions;
- local project serialization.

Potential future integration should be considered only after locating the owning SINGULYAR contract/schema and determining whether a maintained implementation supersedes this prototype. AAPS should consume a versioned contract or adapter, not copy the UI or assume its local JSON is a stable interchange format.

## 5. Separate lead: composition.mjs

A second user-provided lead points to `БИБЛИОТЕКИ/кристалл/composition.mjs` on the same `rumu` ref. Attempts to retrieve the lowercase and uppercase Cyrillic directory variants through the GitHub contents API returned 404. The branch `rumu` itself and the repository README were retrievable, so the repository/ref are confirmed but the exact file path is not.

The direct GitHub page URL also could not be retrieved by the available page reader. This does not establish that the file is absent. Evidence class remains **UNKNOWN** pending an exact resolvable path or immutable blob URL. Do not cite its alleged Capability Registry, primitive registry or extension rules as verified facts until the source is recovered.

## 6. Reuse decision

**Decision: do not duplicate LADOM; do not integrate it into production yet.**

- Preserve the source link and blob identity as historical evidence.
- Treat it as a design reference/prototype, not a production dependency.
- Do not map it to C12 or any other AAPS cycle as an authoritative owner without a source contract.
- Do not create a second composition studio in AAPS.
- If a future use case is approved, first inspect the actual composition primitive/Capability Registry implementation, schema ownership, tests, versioning, licensing and integration surface.

## 7. Next targeted work

1. Resolve the exact path and blob for `composition.mjs` without repeating broad repository searches.
2. Locate tests, consumers, imports and package manifests for the composition module.
3. Identify the source-of-truth contract for project/region data and compare it with LADOM's local `ladom.project.v1`.
4. Inspect the history of the relevant file and its consumers to determine whether the prototype is current, superseded or experimental.
5. Map confirmed capabilities to AAPS only through explicit, reviewed interfaces.

**Conclusion:** LADOM is a real, source-verified local composition prototype worth preserving and studying. It is not yet a production-ready reusable engine and does not replace the missing canonical AAPS C12 specification.
