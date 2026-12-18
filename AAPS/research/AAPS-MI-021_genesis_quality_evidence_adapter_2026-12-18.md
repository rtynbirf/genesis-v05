# AAPS-MI-021 — GENESIS Quality Evidence Adapter

**Date:** 2026-12-18  
**Status:** IMPLEMENTED / CI VERIFICATION PENDING  
**Owner boundary:** GENESIS owns quality criteria and source reports; AAPS owns read-only normalization.

## Implementation

Added:
- `AAPS/integrations/genesis/quality_evidence_adapter.py`
- `AAPS/integrations/genesis/test_quality_evidence_adapter.py`

The parser normalizes explicit `[PASS]`, `[FAIL]`, and `[WARN]` report lines into a versioned AAPS observation. It requires source system, path and immutable revision locator. Unrecognized formats map to UNKNOWN. FAIL dominates PASS; WARN cannot be collapsed into PASS.

## Safety and semantic boundaries

- Does not execute GENESIS validators or inspect media.
- Does not modify GENESIS reports, manifests or assets.
- Does not infer live health from historical reports.
- Does not infer human acceptance or release readiness.
- Preserves report date, domain, source path and source revision.
- This is a report-text adapter, not a parser for every report dialect; unsupported formats remain UNKNOWN.

## Tests

Nine focused unit tests cover validator-log parsing, Markdown QC-table parsing, verdict precedence, summary-total reconciliation, UNKNOWN fallback, required provenance and human-acceptance separation. Earlier adapter CI run 50232756503 passed. Expanded parser v0.2.0 and nine tests were committed afterward; this revision is awaiting its own CI run.

## Next

1. Run the existing AAPS CI workflow.
2. Add fixture-driven parsing for each actual report dialect only after capturing exact source fixtures.
3. Bind evidence references to manifest versions/hashes before exposing any aggregate release-readiness view.
