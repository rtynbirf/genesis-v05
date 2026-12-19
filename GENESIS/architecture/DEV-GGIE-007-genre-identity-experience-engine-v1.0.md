# GENESIS Genre Identity & Experience Engine (G-GIE) v1.0
ID: DEV-GGIE-007
Source: ПРОИЗВОДСТВО.txt, Part I, Stage 1, item 7: "Определение жанра."

## Purpose
Define the intended narrative genre as a testable creative hypothesis and shared production contract. Genre is not medium: animation is a storytelling method, not itself a genre. Genre is not subject, tone, age rating, format or distribution channel.

## Research synthesis
- Cambridge University Press, Narrative and Media: genre conventions help audiences orient expectations, but can also constrain interpretation.
- Library of Congress Moving Image Genre-form Guide: genres are recognized through content, narrative strategy, structure, themes, motifs, settings and characterization; style is relevant but secondary.
- WJEC media studies guidance: genre operates through a repertoire of elements; repetition creates recognition while variation creates freshness; hybrid genres combine conventions.
- University of Tokyo Japanese Media and Popular Culture: genre labels are fluid, culturally negotiated and can combine narrative/stylistic components.
- Animation writing guidance and animation production education sources: animation spans multiple genres; visual language, pacing, character interaction and tone must support the chosen narrative promise.
Design conclusion: establish a clear audience-facing promise, then allow purposeful variation and emergent combinations. Never force a work into a rigid taxonomy.

## Distinctions
Genre = recognizable narrative/experiential convention family.
Subgenre = narrower convention cluster within a genre (handled in item 8).
Tone = emotional manner (warm, playful, eerie, contemplative, etc.; item 9/10 interfaces).
Theme = what the work explores.
Format/medium = series, short, feature, animation technique, etc.
Audience/age = intended viewers and developmental suitability (items 3/4).

## Genre Identity Record
- project_id, genre_record_id, version, status
- primary_genre (one, or explicitly UNCLASSIFIED)
- secondary_genres (zero or more, each with narrative function and relative prominence)
- genre_confidence and evidence
- audience promise (what experience is offered)
- core conventions to honor
- conventions intentionally varied/subverted and why
- narrative evidence: conflict, stakes, character goals, event logic, resolution
- semantic evidence: setting, motifs, iconography, character roles
- formal evidence: structure, pacing, audiovisual codes
- emotional range and prohibited unintended effects
- audience/age compatibility review
- genre drift risks and escalation owner
- approval history and downstream impact links

## Algorithm
1. Load approved purpose, audience, age profile, distribution context and concept.
2. Separate genre candidates from topic, tone, format, visual style and age label.
3. Infer candidate genres from premise, conflict, stakes, character goals, event causality, structure and intended audience experience.
4. For each candidate, gather evidence across narrative, semantic and audiovisual dimensions; do not infer genre from visual style alone.
5. Identify one primary genre when evidence supports it; permit explicitly UNCLASSIFIED / exploratory if it does not.
6. Identify secondary genres only when they materially shape story experience; do not label every decorative influence as a genre.
7. Formulate audience promise in plain language and list conventions expected by that promise.
8. Mark each convention as HONOR / VARY / SUBVERT / NOT_APPLICABLE with creative rationale.
9. Check audience and age suitability without assuming genre determines age rating.
10. Check consistency between genre promise, premise, conflict, character behavior, pacing and intended emotional outcome.
11. Run contradiction and stereotype checks; flag harmful or culturally narrow conventions for human review.
12. Produce a Genre Identity Record and hand off genre/subgenre candidates to item 8 without prematurely deciding subgenre.
13. Re-evaluate at script, storyboard/animatic and editorial gates; detect drift but do not auto-correct creative intent.
14. Human creative lead approves the final genre identity and any deliberate deviation.

## Acceptance criteria
- Genre is distinguished from medium, subject, tone, theme, audience and distribution.
- Primary genre is evidence-based or explicitly UNCLASSIFIED.
- Secondary genres have a stated narrative function.
- Audience promise is understandable and testable.
- Conventions are explicitly honored, varied, subverted or marked inapplicable.
- Genre is consistent with story evidence, not merely a marketing label.
- Audience/age suitability is reviewed separately.
- Deliberate hybridization and genre innovation remain allowed.
- Human approval and version history exist.

## Outputs
Genre Identity Record; Genre Evidence Matrix; Audience Promise Statement; Convention Decision Map; Genre Consistency Review; Genre Drift Log; Item 8 Handoff Package.

## Integration
Inputs: items 1-6, concept package, research package.
Outputs: approved genre identity to item 8 (subgenre/hybrid), item 9 (artistic concept), item 10 (emotional impact), story development, character, visual language, sound, editing and marketing.
No downstream stage may silently change approved genre identity; propose a versioned change with impact analysis.

## GENESIS project note
Do not assume the educational animation project must be "educational genre" alone. Its final genre is not yet approved. Candidate combinations must be tested against actual story, conflict, emotional promise and child/family audience. Educational purpose is a project function, not automatically a narrative genre.


## Cross-cutting GENESIS Emergence Narrative interface

ENA (GENESIS-EMERGENCE-NARRATIVE-001) treats the work as becoming and causal transformation, not a static catalog. This engine retains its own decision ownership and supplies/consumes transformation context through the shared contract: initial conditions → trigger/difference → interaction → state transition → observable consequence → evidence. The twelve ENA verbs are non-linear operators, not a mandatory stage order. This interface does not transfer this engine's authority to ENA, silently infer its fields, or alter existing approval/gate ownership. See GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md.
