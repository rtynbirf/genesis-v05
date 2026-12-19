# FTI — Format Topology Intelligence v1.0
**Position:** SRC-POS-0001  
**Source:** ПРОИЗВОДСТВО.txt, stage 1, line 22  
**Original:** Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат.

## Purpose
Determine one or more viable work-formats from the creative problem, without treating the source list as a closed taxonomy or forcing a single winner prematurely.

## PID0 → PID1 synthesis
The mechanism combines:
- brief/constraint interpretation: purpose, audience, resources, scope and technical context (Pearson Creative Media);
- story/purpose-first format selection and platform contribution (transmedia design);
- segmenting, coherence and generative activity for instructional video (multimedia-learning research);
- accessibility as a format-level requirement: captions, transcripts, audio description and accessible playback (W3C WAI);
- portfolio thinking: a core work may coexist with independent complementary extensions, but no extension may be mandatory to understand the core.

Sources:
- https://qualifications.pearson.com/content/dam/pdf/btec-international-level-3/creative-media/specification-and-sample-assessments/Creative%20Media%20Delivery%20Guide%20290420%20FINAL.pdf
- https://www.cambridge.org/core/books/abs/cambridge-handbook-of-multimedia-learning/multimedia-learning-with-instructional-video/ECE19433A23D0608BD6EE81CA7D224F2
- https://www.w3.org/WAI/media/av/
- https://www.frontiersin.org/journals/communication/articles/10.3389/fcomm.2025.1692175/full
- https://www.screenaustralia.gov.au/wp-content/uploads/2026/02/Transmedia-production-bible-template.pdf

## Critical synthesis
A format cannot be chosen from genre, budget or platform alone. Metrics such as reach cannot substitute for creative effectiveness. A single-format decision can prematurely close a better hybrid route. Conversely, transmedia expansion creates cost, governance and continuity burdens; it must not be added merely because multiple channels exist. Educational video has specific cognitive-design constraints. Accessibility is not a late export task.

## FTI algorithm
1. Normalize the project brief; retain source statements and provenance.
2. Extract intended experience, narrative/knowledge payload, audience assumptions, distribution context, constraints and accessibility needs.
3. Generate candidates from an extensible ontology: feature film, short film, series, episode, educational video, advertising, interactive work, live/immersive work, audio work, publication, hybrid and unknown/custom.
4. Evaluate each candidate against purpose-fit, expressive capacity, audience/context fit, feasibility, distribution fit, accessibility, extensibility and reversibility.
5. Apply hard constraints first; never compensate for a violated legal, safety, rights or delivery constraint with a high score.
6. Keep Pareto-nondominated candidates; do not collapse incomparable creative options into a false precision ranking.
7. Generate hybrid/portfolio routes only where each component contributes distinct value and the core experience remains independently understandable.
8. Return recommendation set, trade-offs, unknowns, evidence requirements and decision rationale. Human approval is required for irreversible commitment.
9. Re-evaluate when purpose, audience, resources, platform, rights or technology changes.

## Data contract
Input: ProjectBrief, constraints, evidence records, optional approved purpose/audience records.  
Output: FormatDecisionPackage { candidates[], rejected[], tradeoffs[], assumptions[], unknowns[], evidence_gaps[], decision_status, provenance[] }.
Each candidate records format_id, components, score_vector, hard_constraint_results, rationale, risks, reversibility and confidence. Scores are ordinal/normalized only for comparison within a project; not universal quality claims.

## State model
CAPTURED → CANDIDATES_GENERATED → EVALUATED → HUMAN_REVIEW → APPROVED or REVISION_REQUIRED.
No automatic transition to APPROVED.

## Acceptance criteria
- Unknown/custom formats remain possible.
- Multiple viable candidates can be returned.
- Hard constraints cannot be overridden by weighted scores.
- Hybrid components require distinct contribution.
- Missing evidence is represented as UNKNOWN, never fabricated.
- Re-evaluation preserves prior decision and rationale.
- Tests cover constraints, Pareto preservation, extensibility and approval gate.

## Status
Specification and reference implementation are initial candidate implementation. Not yet integrated into a live production run. Position remains OPEN until CI and integration evidence are recorded.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and supplies/consumes transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer this engine's authority to ENA, silently infer its fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
