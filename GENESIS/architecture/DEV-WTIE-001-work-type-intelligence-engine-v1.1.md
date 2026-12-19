# GENESIS — Work Type Intelligence Engine (WTIE) v1.1
- Source: AAPS production position registry, SRC-POS-0001
- Exact source wording: "Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат."
- Stable ID: DEV-WTIE-001-INTAKE
- PID model: PID0 knowledge field -> PID1 emergent mechanism
- Status: INTAKE SCHEMA VALIDATOR IMPLEMENTED; CI VERIFIED; canonical production classification remains WTIE v1.0

## Authority boundary\nThis v1.1 component is an intake-schema validator and orthogonal-facet preservation layer. It is not a second production classifier and does not replace the canonical root module `work_type_intelligence_engine.py` (WTIE v1.0), its approval/impact APIs, or the live `А ПОЧЕМУ?` production validator. The canonical v1.0 module remains the authoritative classifier until a separately tested migration proves behavioral equivalence.\n\n## Purpose
Determine and represent the work's production form without forcing a single exclusive label. The source examples mix different dimensions: duration/scale (feature, short), serialization (series, episode), purpose/content orientation (educational), market/function (advertising), and an open catch-all (other). WTIE therefore decomposes a brief into orthogonal facets and preserves valid combinations.

## PID0 knowledge synthesis
1. NASA Systems Engineering Handbook: elicit stakeholder needs, goals, constraints, use scenarios; distinguish need from solution and retain traceability. Adopted as requirements-first, implementation-neutral framing.
2. NASA Decision Analysis: identify alternatives, criteria, uncertainties and impacts; do not prematurely collapse alternatives. Adopted as parallel candidate forms and explicit decision records.
3. SMPTE Interoperable Master Format (ST 2067): one audiovisual master may support long-form, episodic, advertising and short-form delivery. Adopted as separation of creative work identity from delivery/packaging formats.
4. Linux From Scratch as an engineering analogy: derive a reproducible build from declared components and dependencies, rather than inheriting an opaque preset. Adopted as an explicit, inspectable work-form profile; not treated as an audiovisual taxonomy.
5. The supplied production list itself: the examples are heterogeneous. This is treated as evidence that a flat enum is structurally inadequate.

Sources:
- https://www.nasa.gov/reference/4-0-system-design-processes/
- https://nodis3.gsfc.nasa.gov/displayAll.cfm?Internal_ID=N_PR_7123_001B_&page_name=all
- https://www.smpte.org/standards/st2067

## Emergent design
A Work Form Profile contains independent dimensions:
- narrative_structure: standalone | episodic | serial_arc | anthology | non_narrative | unknown
- scale: feature | short | micro | modular | unknown (duration is separate and not inferred)
- content_modes: animation, live_action, motion_graphics, mixed_media, interactive, etc.
- intent_modes: entertainment, education, information, advertising, art, training, other
- unit_role: series | season | episode | special | standalone_work | segment | unknown
- delivery_targets: zero or more channels/platform classes; explicitly outside the creative work identity
- constraints: runtime, aspect ratios, language, accessibility, legal/brand, budget/schedule; unknowns stay unknown
- alternatives: competing candidate profiles, with rationale and evidence
- decision: proposed/approved/deferred; approval authority and provenance

No dimension is inferred from another. For example, "educational" does not imply short; "episode" does not imply a single platform; "advertising" does not imply live action. A work can be simultaneously animated + educational + episodic + short-form.

## Algorithm
1. Preserve exact source request and provenance.
2. Extract explicit facts, constraints and unknowns from the brief.
3. Map facts to orthogonal dimensions; do not guess missing values.
4. Generate multiple compatible candidate profiles when ambiguity or genuine alternatives exist.
5. Check cross-dimension consistency and identify contradictions.
6. Build a dependency graph of decisions; keep platform, audience, age, genre, purpose and duration as linked but separately owned positions.
7. Evaluate candidates against declared needs, feasibility, reversibility, interoperability and evidence quality; never invent weights.
8. Return recommendation plus viable alternatives and unresolved questions.
9. Require human approval for irreversible/high-impact classification decisions.
10. Version the approved profile; changes create impact analysis, not silent overwrite.
11. Emit machine-readable profile and downstream interface events.
12. Feed production/release evidence back into PID0 as reusable knowledge, preserving origin and confidence.

## Acceptance criteria
- Heterogeneous labels are not forced into one enum.
- Multiple orthogonal facets can coexist.
- Unknown is distinct from false/none.
- No unsupported duration, platform, audience, genre or purpose inference.
- Contradictions are reported, not silently resolved.
- Alternatives and rationale remain traceable.
- Approval state is explicit.
- Deterministic validation and unit tests pass.

## Integration contract
Input: project brief, explicit constraints, source provenance, optional candidate profiles.
Output: validation result, normalized facets, alternatives, issues, approval requirement.
Interfaces: PPIE (purpose), ACIE (audience), age profile, genre/concept, platform/distribution and duration are references only; WTIE must not decide their owned fields.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and exchanges transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer authority, infer fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
