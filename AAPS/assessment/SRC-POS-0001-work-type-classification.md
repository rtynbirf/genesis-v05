# SRC-POS-0001 — Work Type Classification Assessment

- Source position: AAPS Part I / Stage 1 / Position 1
- Exact source wording: Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат.
- Assessment state: IMPLEMENTATION_EVIDENCE_PRESENT; HUMAN_ACCEPTANCE_PENDING
- Registry state: UNASSESSED (intentionally unchanged; this document is not an approval)
- Primary mechanism: canonical GENESIS WTIE v1.0 at `work_type_intelligence_engine.py`
- Supporting mechanism: DEV-WTIE-001-INTAKE v1.1 at `GENESIS/wtie/work_type_intelligence_engine.py`

## Finding

The source examples mix independent dimensions and must not be encoded as one exclusive enum. Work form, purpose, narrative structure, medium, distribution and deliverables are distinct facets. A work can be an educational animated short episode distributed on the web while also producing accessibility and vertical derivatives.

## PID0 synthesis

- NASA systems engineering: preserve stakeholder needs, constraints, requirements traceability and verification.
- NASA decision analysis: retain alternatives, uncertainties, impacts and decision rationale rather than collapsing options prematurely.
- SMPTE IMF: separate the creative work/master from delivery packages and distribution derivatives.
- Linux From Scratch (analogy): explicit components, declared dependencies and reproducible validation; not treated as an audiovisual taxonomy.

## PID1 mechanism and ownership

The canonical WTIE v1.0 remains authoritative for production classification, proposal generation, hierarchy/branches and impact analysis. The v1.1 intake validator is a boundary-preserving schema validator only; it must not become a parallel source of classification truth. PPIE owns purpose semantics, ACIE owns audience context, and distribution/delivery planning owns platform-specific decisions. WTIE may reference these domains but must not overwrite their owned fields.

## Real-project evidence

Project profile: `GENESIS/production/apo-chemu/WORK_TYPE_PROFILE.json`.

Current proposal:
- Work form: SERIES
- Purpose: EDUCATION
- Narrative: EPISODIC
- Medium: UNKNOWN (not inferred)
- Distribution: WEB
- Deliverables: MAIN_RELEASE, VERTICAL_CUT, ACCESSIBILITY_VERSION

Evidence sources and claims are recorded per dimension in the project profile. The profile explicitly remains `PROPOSAL_NOT_APPROVED`. No human approval is fabricated.

## Verification

- WTIE intake CI run: [50421832031](https://github.com/rtynbirf/genesis-v05/actions/runs/50421832031) — SUCCESS.
- The run's `test` job completed successfully.
- Existing canonical production-profile contract tests are in `GENESIS/wtie/test_wtie_project_profile.py`.
- This assessment adds evidence-file existence checks and confirms that unknown production medium remains unknown; the next workflow run must verify these new assertions.

## Alternatives retained

1. Keep WTIE v1.0 canonical and use v1.1 only as intake validation (selected engineering architecture; no project classification approval implied).
2. Migrate to a unified successor only after behavioral-equivalence tests cover all v1.0 APIs and live production validator behavior.
3. Keep multiple candidate profiles where evidence supports genuine alternatives.

## Open issues

- Execute the strengthened project-profile test in CI.
- Verify all WTIE consumers use the canonical v1.0 API and no duplicate classifier has become authoritative.
- Complete integration evidence against the actual production graph.
- Obtain the required project decision approval before changing the profile's decision state.


## CI verification update — 2026-12-19

The three previously running workflows have now completed. Latest-attempt job results were fetched directly from GitHub Actions:

| Workflow | Run | Job | Conclusion |
|---|---:|---|---|
| PENTAD | 50458911256 | pentad | success |
| GENESIS integration | 50458911262 | genesis | success |
| WTIE intake and real-project evidence | 50458911267 | test | success |

This verifies the current integration branch's workflow jobs, not production release readiness or human acceptance.

## Remaining acceptance criteria for this position

1. Preserve the root `work_type_intelligence_engine.py` as canonical WTIE v1.0; the `GENESIS/wtie/work_type_intelligence_engine.py` v1.1.1 remains an intake validator, not a second classification authority.
2. Keep the six classification facets independent: work form, purpose, narrative, medium, distribution and deliverables.
3. Preserve unsupported/unknown facts as UNKNOWN; do not infer medium, runtime, season count or approval.
4. Keep evidence references resolvable and traceable to repository artifacts.
5. Production-validator integration already exists: it imports canonical WTIE v1.0, recomputes the project profile and checks the expected classification and proposal state. The remaining gap is explicit regression coverage that WTIE production branches correspond to the live production graph without mutating gate statuses or sign-offs. A new test for this boundary has been committed; its CI result is pending.
6. Keep the project profile at `PROPOSAL_NOT_APPROVED` until a valid decision record exists.

The three preceding CI workflows are green. The additional production-graph routing regression is committed and awaits its own CI result. The registry remains `UNASSESSED`.


## Production branch evidence map — 2026-12-19

Added `GENESIS/production/apo-chemu/WTIE_PRODUCTION_BRANCH_MAP.json`. It binds the three WTIE branches emitted by the live `apo-chemu` profile to existing repository artifacts:

- `series_continuity`: pipeline, all three episode data records and the shared character bible.
- `learning_design`: science cards, episode screenplay and science/safety review.
- `deliverable_packaging`: release manifest, checksums, master, vertical derivative, captions and thumbnail.

All 15 mapped source paths were checked against GitHub. Text artifacts were fetched as UTF-8; media binaries were verified via base64 retrieval because the file API correctly does not decode binary assets as UTF-8. This proves artifact existence, not editorial acceptance or independent quality.

Added `test_wtie_branches_resolve_to_real_production_evidence` to `GENESIS/wtie/test_wtie_project_profile.py`. It checks that all three branches are generated, every mapped artifact exists in the checkout, and medium/approval remain UNKNOWN / PROPOSAL_NOT_APPROVED. The earlier graph-contract test remains in place.

Latest CI for commit `373463beb79d3668e4bb40f714ca624067abe3c3`:
- WTIE intake and real-project evidence tests: queued (run 50459737120).
- WTIE tests: queued (run 50459737104).
- AAPS GENESIS read-only integration: queued (run 50459737096).
- GENESIS watch: queued (run 50459737100).
- PENTAD: queued (run 50459737093).

No PASS is claimed for this new test until the corresponding CI job completes. Registry record SRC-POS-0001 remains UNASSESSED; this assessment is evidence for review, not a decision or acceptance.
