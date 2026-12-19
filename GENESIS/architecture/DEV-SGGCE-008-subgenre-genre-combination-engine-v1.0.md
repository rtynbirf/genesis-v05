# GENESIS — Subgenre & Genre Combination Engine (SGGCE) v1.0
ID: DEV-SGGCE-008
Source: ПРОИЗВОДСТВО.txt, Part I / Stage 1 / Item 8: "Определение поджанра и сочетания жанров."

## Mission
Refine the approved Genre Identity Record (item 7) into a functional, evidence-backed subgenre and hybrid-genre architecture. Preserve creative freedom: taxonomy is descriptive, not prescriptive.

## Research synthesis
- Cambridge University Press, Narrative and Media: genre conventions orient audience expectations but may also constrain interpretation.
- University of Tokyo Japanese Media and Popular Culture: genre labels are processes of classification; media texts can fuse narrative and stylistic components.
- Genre Across Borders: genre analysis includes sociological/industry, aesthetic/textual and audience dimensions.
- Film genre scholarship distinguishes subgenres (specific variants within a genre) from hybrids (interaction/fusion of multiple genres).
- Recent 2026 category-hybrid research suggests that the pattern/contrast between primary and secondary categories matters, not merely the number of categories.
- Research on genre lifecycles and prototype categories supports flexible, evolving boundaries rather than rigid necessary-and-sufficient checklists.
Design synthesis: subgenre is a refinement; hybridization is a relationship; neither is a mandatory label. The system tests how each element changes story mechanics and viewer experience.

## Scope / boundaries
Item 7 owns the primary genre identity. Item 8 refines it and proposes combinations; it cannot silently rewrite item 7.
Item 9 owns artistic concept. Item 10 owns intended emotional impact. Item 11 owns educational/entertainment/information balance.
Do not confuse genre/subgenre with theme, topic, tone, style, format, medium, production technique, audience age or marketing tag.

## Model
Each genre component stores:
- component_id, canonical_label (optional), open_label, taxonomy_source/version
- role: PRIMARY / SUPPORTING / LOCAL / EXPERIMENTAL
- parent_genre (for subgenre)
- narrative_function and audience_experience_function
- evidence: plot mechanics, conflict, stakes, character roles, event causality, structure
- semantic/formal evidence, if relevant
- convention_set: HONOR / VARY / SUBVERT / NOT_APPLICABLE, rationale
- prominence by sequence/episode/act (optional, evidence-based)
- compatibility relation to other components
- confidence, uncertainty and human notes

Relationships:
- SUBGENRE_OF: narrower variant within a parent genre.
- FUSION_WITH: conventions interact and create a unified new experience.
- COEXISTS_WITH: genres coexist but remain distinguishable.
- FRAME_SWITCH: a deliberate transition in which one genre temporarily governs a section.
- CONTRASTS_WITH: productive tension is intended and explained.
- REJECTED_AS_LABEL: candidate considered but not supported by story evidence.

## Algorithm
1. Load approved item-7 Genre Identity Record; if absent/unapproved, return BLOCKED or NEEDS_PARENT_APPROVAL.
2. Load concept, audience, age profile, story outline and intended audience promise.
3. Separate candidate subgenres from themes, tones, visual styles, formats and marketing labels.
4. Generate candidate subgenres beneath the approved primary genre; do not assume the taxonomy is complete.
5. For each candidate, require distinguishing narrative mechanics and evidence; a mere setting or costume is insufficient.
6. Generate secondary genre candidates only where they materially affect plot logic, character goals, conflict, stakes, structure or viewer experience.
7. Classify relationships as FUSION_WITH, COEXISTS_WITH, FRAME_SWITCH, CONTRASTS_WITH or reject.
8. Test pairwise and group compatibility: causal logic, stakes, tonal contract, character behavior, audience promise and resolution.
9. Detect productive contrast versus incoherent collision. A contrast is allowed when intentional, legible and dramatically functional.
10. Estimate prominence across acts/sequences using evidence; do not convert uncertain judgments into false precision or rigid percentages.
11. Test age/audience suitability independently; do not infer age rating from genre names.
12. Evaluate convention decisions HONOR/VARY/SUBVERT/NOT_APPLICABLE and require rationale for variation/subversion.
13. Explore emergent combinations: describe the new experience in plain language first; only then propose a provisional name.
14. Compare candidate combination with item-7 promise and item-9 concept; flag conflicts instead of silently changing them.
15. Produce versioned Subgenre & Hybrid Map, evidence, uncertainty, rejected alternatives and impact report.
16. Human creative lead approves, revises or rejects. Revisions to primary genre route back to item 7.
17. Re-evaluate at outline, script, storyboard/animatic and editorial gates; log drift and deliberate evolution.

## Decision logic
- A subgenre requires a meaningful narrowing of narrative conventions within a parent genre.
- A secondary genre requires a distinct and material contribution to narrative or audience experience.
- A hybrid requires interaction/fusion, not simply two labels on a poster.
- Coexistence is valid when components remain distinct but jointly serve the work.
- Frame switching is valid when a section deliberately changes governing conventions and the transition is intelligible.
- Contrast is valid when its creative purpose and audience legibility are documented.
- If evidence is insufficient, keep the candidate PROVISIONAL or UNCLASSIFIED.
- No arbitrary universal genre weights or fixed percentage recipe.

## Outputs
Subgenre Profile; Genre Component Graph; Hybrid Relationship Map; Convention Interaction Matrix; Sequence-level Genre Prominence Map (when useful); Audience Promise Impact Report; Genre Compatibility & Contradiction Report; Emergent Genre Proposal; Rejected Candidate Log; Item 9 Handoff Package; Change/Approval History.

## Acceptance gate
Approved item-7 parent record; each subgenre has parent and differentiating evidence; each secondary genre has a stated function; every pair/group relation is classified; compatibility/contradiction review completed; audience promise and age suitability checked separately; experimental labels remain provisional; rejected candidates and uncertainty retained; human creative approval recorded; downstream impacts linked.

## GENESIS application note
Do not assign a final genre recipe to the educational animation project at this stage. Educational purpose is not automatically a genre. The eventual work may use adventure, comedy, mystery, fantasy, science-fiction or other components only if the actual story earns them. Preserve the possibility that the project invents a distinctive combination.

## Status
Specification and validator implementation recorded in GitHub. Test execution, CI, integration and project-specific genre approval remain separate gates.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and exchanges transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer authority, infer fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
