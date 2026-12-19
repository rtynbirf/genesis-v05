# GENESIS — Emergence & Becoming Principle v1.0

**Status:** proposed architectural amendment; isolated branch, not yet merged or production-approved.  
**Scope:** narrative architecture, episode design, screenplay/storyboard/animatic handoff, production artifacts and acceptance evidence.

## 1. Governing definition

**GENESIS is a process of birth, emergence and becoming.** It is not a catalogue of origins, objects, facts or definitions.

The governing narrative question is: **What emerges, from what conditions, through which interactions and transformations, how can we test our explanation, and what new possibility follows?**

The twelve action verbs form the semantic backbone:

1. Возникать — establish an initial condition, tension, need or event.
2. Различаться — make a meaningful difference perceptible.
3. Взаимодействовать — show entities, forces, conditions or ideas affecting one another.
4. Изменяться — make a before/after transformation observable.
5. Повторяться — revisit an event or test under comparable conditions.
6. Обнаруживать закономерность — let a pattern emerge from observations, not narrator assertion alone.
7. Упорядочивать — organize observations into a usable model or relationship.
8. Проверять — test the model against evidence, counterexamples or changed conditions.
9. Обобщать — state a bounded principle supported by evidence.
10. Передавать — transfer the principle to a new situation, scale or context.
11. Перестраивать — revise the model when evidence or conditions change.
12. Порождать новое — end with a consequence, question, capability or next process that follows.

These verbs are not a rigid twelve-scene template. They define a traceable process graph. Episodes may loop, branch or compress; they may omit a verb only when its function is demonstrably inapplicable. They may not replace observable transformation with an inventory or lecture.

## 2. Episode-level narrative contract

Every episode brief and screenplay must specify:

- Genesis question: one concrete question about emergence or change.
- Initial state: what exists before the change; shown, not merely named.
- Trigger and conditions: what causes or enables the process; distinguish known causes from hypotheses.
- Distinctions: which differences matter and how the viewer can perceive them.
- Interactions: what acts on what; identify feedback or reciprocal effects where relevant.
- Transformation: observable state change with a clear before/after.
- Repetition and comparison: what is repeated or compared and what is held constant; explain when repetition is not scientifically appropriate.
- Pattern: the relationship inferred from observations, with uncertainty and limits.
- Test: a safe, age-appropriate check, prediction, counterexample or evidence review.
- Model and generalization: a simple explanation that does not claim more than evidence supports.
- Transfer: a new context in which the idea can be recognized or used.
- Next emergence: a meaningful consequence or open question that follows.

Label observation, hypothesis, model, metaphor and verified claim distinctly. Metaphors may aid comprehension but must never masquerade as physical mechanisms.

## 3. Scene and shot acceptance

A scene is not accepted merely because it contains a fact, character, object or attractive image. Its function must be one or more of: establish a condition/question; reveal a meaningful difference; cause or expose an interaction; make a transformation visible; compare repetitions/outcomes; reveal a pattern; test or revise an explanation; transfer or generate a new question.

For each key scene, record these fields: scene_id, process_function, state_before, action_or_interaction, state_after, viewer_observation, evidence_or_source, continuity_dependencies, safety_notes, duration_intent.

If state_before and state_after are identical, justify the role (suspense, control condition, failed test or deliberate pause). Decorative repetition is not process evidence.

## 4. Child comprehension and pacing

- Prefer one perceptible change per beat; avoid dense narration and stacked terminology.
- Let a character notice, wonder, predict, try, compare and revise. Do not have an adult/AI simply deliver the answer.
- Show causal action and consequence in the image whenever possible; narration supports rather than substitutes for visual evidence.
- Introduce terminology only after the viewer has encountered the phenomenon it names.
- Preserve uncertainty honestly; a failed test or changed explanation can be a productive story event.
- A child should be able to retell the central change using what they saw, with adult reading/support where appropriate.

## 5. Production pipeline integration

| Existing artifact / gate | Required amendment |
|---|---|
| Episode brief / science card (G0) | Genesis question, initial conditions, process map, claim-vs-hypothesis labels, evidence and limits. |
| Safety card (G1) | Assess every proposed interaction, transformation, repetition and transfer; distinguish demonstration from instructions for independent repetition. |
| Screenplay (G2) | Dramatic progression: question → observation → hypothesis → interaction/test → changed understanding → transfer/next question. |
| Direction / storyboard (G3) | Show state transitions, visual contrasts, causal action, spatial continuity and evidence-bearing shots. |
| Sound (G4) | Sound cues may clarify change, rhythm or feedback; they must not falsely imply physical cause or replace visual evidence. |
| Animatic (G5) | Validate timing, legibility, comparison windows, repetition and comprehension without explanatory narration. |
| Final master (G6) | Check that rendered sequence preserves process logic and editing has not removed causal beats. |
| Release (G7) | Include versioned process map and accepted artifacts in provenance/release evidence. |

This principle does not replace science, safety, identity, visual-canon, human sign-off, rights or release requirements. It adds a cross-cutting narrative/process acceptance dimension.

## 6. Required process map

Each episode maintains a compact machine-readable process map. Minimum contract example:

~~~json
{
  "schema": "genesis-emergence-process",
  "schema_version": "1.0.0",
  "episode_id": "apo-chemu-001",
  "genesis_question": "...",
  "states": [{"id": "S0", "description": "..."}],
  "transitions": [{
    "id": "T1",
    "from": "S0",
    "to": "S1",
    "trigger": "...",
    "interaction": "...",
    "observable_change": "...",
    "evidence_refs": [],
    "claim_type": "observation"
  }],
  "tests": [],
  "patterns": [],
  "generalization": {"statement": "...", "limits": []},
  "transfer": [],
  "next_emergence": "...",
  "human_review": {"status": "PENDING", "reviewer": null}
}
~~~

This is a contract example, not an assertion that existing episode data has already been migrated. IDs and evidence references must resolve to real artifacts. No fabricated evidence, status or sign-off is permitted.

## 7. Acceptance criteria

An episode passes the emergence-principle review only when all applicable checks pass:

1. Process, not catalogue: the central subject is shown emerging or changing, not merely described.
2. Causal legibility: key interactions and consequences are visually or audibly traceable.
3. Observable transition: at least one meaningful before/after state change is present.
4. Evidence discipline: observation, hypothesis, model, metaphor and verified claims are distinguished.
5. Pattern earned: generalization follows from observations/tests and includes limits.
6. Active verification: an age-appropriate test, comparison, prediction or explicit evidence check occurs.
7. Transfer: the idea is recognized in a new context or a justified next question is opened.
8. Continuity: state, character, camera, spatial and temporal continuity remain coherent.
9. Child clarity: no unnecessary information density; the central transformation can be followed audiovisually.
10. Production traceability: process-map nodes and evidence references resolve; human approvals remain separate from automated checks.

A failed criterion returns the affected brief/scene/artifact to revision with impact analysis; it does not silently rewrite science or visual canon.

## 8. Change control and rollout

- This document is a proposed cross-cutting amendment. Existing approved source artifacts remain unchanged until reconciled and accepted through the append-only decision log.
- First perform a read-only audit of all episode briefs, science cards, screenplays, storyboards, animatic plans and pipeline manifest entries.
- Classify each finding MATCH, GAP, CONFLICT or NOT_ASSESSED, with exact file path and source fingerprint.
- Prioritize episode-level pilots; update the shared template only after one pilot proves the contract useful.
- Update production statuses only when artifacts, validator and human sign-offs actually support the change.
- Preserve existing gate meanings; this document alone never implies G0–G7 PASS.

## 9. Non-goals

This principle does not authorize automatic production, override human approvals, invent scientific mechanisms, force every episode into the same beat sheet, or turn every topic into an origin story. It requires the story to reveal a meaningful process of becoming appropriate to its subject.
