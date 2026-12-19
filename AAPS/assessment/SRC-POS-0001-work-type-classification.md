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
