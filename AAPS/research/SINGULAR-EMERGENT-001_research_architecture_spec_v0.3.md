# SINGULAR EMERGENT — Research Architecture Specification v0.3

**ID:** SE-001  
**Status:** PROPOSED, SELF-AUDITING RESEARCH SPECIFICATION v0.3 — not an approved ontology, production runtime, or new AAPS subsystem  
**Workspace:** `rtynbirf/genesis-v05/AAPS/research/`  
**Date:** 2026-12-28  
**Scope:** cross-domain method for inquiry, model construction, method comparison, evidence reconciliation, architectural self-audit, and controlled revision  
**Integration rule:** reuse existing GENESIS, SINGULYAR, COMMONS, POLYMATH OS, and AAPS mechanisms through versioned adapters; do not create duplicate schedulers, registries, evidence stores, policy gates, or generic agent runtimes.

## 0. Executive decision

SINGULAR EMERGENT is specified here as a **meta-method for disciplined inquiry and model evolution**, not as a claim that one philosophical doctrine describes all reality and not as a universal machine that autonomously decides what is true.

Its purpose is to help a person or team investigate a question without prematurely forcing the subject into inherited categories; compare methods without flattening their differences; preserve disagreement and uncertainty; construct provisional models; test those models where testing is possible; and revise both conclusions and the method itself.

The name does not imply that every outcome is emergent. Emergence is a candidate explanation that must earn its status through explicit criteria and comparison with alternatives.

This specification is deliberately bounded. It defines a common research protocol and artifact contracts. It does not claim that a single protocol can replace domain-specific scientific, historical, interpretive, engineering, legal, or ethical standards.

## 1. Problem statement

Research workflows commonly fail in several recurring ways:

1. A framework's starting assumptions become invisible and are protected from criticism.
2. A method is applied outside the conditions in which it was validated.
3. Different meanings are collapsed because they share a word, diagram, metric, or label.
4. A useful model is mistaken for the thing it models.
5. A correlation, sequence, analogy, or narrative is promoted to a causal explanation without adequate evidence.
6. Disagreement between sources is silently resolved by ranking, recency, authority, or majority vote.
7. A successful local test is generalized beyond the tested conditions.
8. A system records conclusions but loses the origin, context, transformations, and rejected alternatives behind them.
9. New subsystems are created despite existing mechanisms that already own the capability.
10. A framework describes self-correction but has no operational mechanism that can actually correct its own assumptions.

SINGULAR EMERGENT must make these failure modes visible and testable. It is not expected to eliminate all uncertainty or guarantee truth.

## 2. Scope and non-goals

### In scope

- framing questions and boundaries;
- distinguishing observations, records, interpretations, hypotheses, models, values, and decisions;
- mapping entities, properties, relations, processes, conditions, and scales;
- comparing methods and source traditions;
- preserving disagreement, ambiguity, and missing evidence;
- generating competing explanations;
- selecting domain-appropriate tests;
- evaluating model fit, predictive performance, explanatory reach, and practical consequences;
- recording limitations and rejected explanations;
- revising the research method and its own specification;
- connecting research outputs to existing production and decision workflows.

### Explicit non-goals

- declaring a final metaphysics or universal ontology;
- claiming that all phenomena are reducible to one vocabulary;
- claiming that all knowledge is subjective or that external reality is inaccessible;
- treating usefulness as proof of truth;
- treating consensus, age, prestige, novelty, or popularity as proof;
- claiming machine consciousness, subjective experience, personhood, or moral agency;
- replacing domain experts, human authorization, or domain-specific validation;
- creating a new generic agent framework, task scheduler, evidence ledger, event store, DAG engine, or quality gate;
- automatically promoting research conclusions into production policy.

## 3. Foundational commitments — provisional and revisable

These are operating commitments for inquiry, not untouchable truths about the ultimate structure of reality.

**C1 — Reality is not identical to its descriptions.** A model, measurement, narrative, or interface is an artifact within the world of inquiry; it does not exhaust its subject. This commitment does not establish a complete metaphysical account of reality or guarantee that reality is fully knowable.

**C2 — Distinctions are useful and may be real without implying isolation.** Analysis may separate aspects, scales, components, and variables. The separation is a research operation and must not be confused with proof that the separated aspects are independent.

**C3 — Relations are candidates for investigation, not automatic explanations.** A relation may be causal, constitutive, temporal, statistical, semantic, institutional, analogical, or merely asserted. Its type and evidence must be stated.

**C4 — Change and stability both require explanation.** Neither process nor permanence is privileged in advance. The relevant temporal and spatial scales are declared for each inquiry.

**C5 — The observer and instruments are part of the research situation.** Their effects, limitations, incentives, and transformations of data must be considered where relevant. This does not imply that the subject is created by the observer.

**C6 — Methods are conditional tools.** A method is evaluated against its target, assumptions, operating conditions, failure modes, and domain standards.

**C7 — Claims remain revisable in proportion to their evidence.** Revision is not arbitrary: it must identify what evidence, reasoning, or changed conditions justify the update.

**C8 — Unknown is a valid result.** The system must be able to abstain, preserve competing explanations, or report that evidence is insufficient.

### 3.1 The whole, system boundaries, and epistemic limits

The phrase “reality as a whole” may express a useful refusal to mistake an analytical partition for an independently existing universe. It does not, by itself, supply an operational model or an empirical discovery.

The claim that “nothing outside the whole is needed to explain the whole” is true by definition if “whole” means absolutely everything; in that form it is tautological and cannot discriminate between explanations. It must not be used as evidence for a particular ontology, causal structure, or research method.

For every concrete inquiry:
- define a **provisional system boundary** for the question, not a final boundary around all reality;
- identify relevant exchanges across that boundary and treat the subject as open when evidence indicates external dependencies;
- permit nested, overlapping, and competing boundaries where different questions require them;
- distinguish a methodological whole (the full set of factors included in one analysis) from a metaphysical claim about all that exists;
- state what is outside the current model and why, rather than silently treating it as nonexistent or irrelevant.

The fact that an observer, instrument, or model is part of reality does not make the model equivalent to its subject, nor does it remove the need for independent checks. Reflexivity is a requirement to examine the research process, not a substitute for evidence.

## 3.2 Architecture self-audit: no protected assumptions

SINGULAR EMERGENT must apply its inquiry protocol to its own definitions, records, methods, governance, and integration architecture. No commitment, criterion, schema, process step, or boundary is exempt merely because it appears in this specification.

The following are **current operating constraints**, not inviolable truths:
- claims must be scoped and traceable;
- analytical distinctions must remain revisable;
- evidence and interpretation should be distinguishable where the distinction is meaningful;
- emergence requires evidence beyond surprise or complexity;
- consequential actions require the authorization of the system that owns the action;
- integrations should reuse existing owners unless a demonstrated gap justifies change.

Even these constraints may be challenged. However, changing a constraint does not silently erase the safety, legal, ethical, provenance, or authorization obligations imposed by the environment. The framework may revise its own method; it cannot grant itself permissions it does not possess.

### Required self-audit questions

For every major version and whenever a material defect is reported, evaluate:

1. **Circularity:** Does the framework use its own definitions as evidence that those definitions are correct?
2. **Self-sealing:** Can any conceivable result count against a core claim, method, or architecture choice?
3. **Category imposition:** Does the record model force phenomena into distinctions that do not fit the domain?
4. **False unity:** Does integration erase meaningful differences, local validity conditions, or minority evidence?
5. **False fragmentation:** Does specialization hide dependencies or interactions relevant to the question?
6. **Abstraction loss:** Which details are discarded, and could those details reverse the conclusion?
7. **Boundary blindness:** Which external dependencies, nested systems, or overlapping boundaries are excluded?
8. **Method monoculture:** Is one favored method being applied where another domain-specific method is more valid?
9. **Metric capture:** Are proxies or acceptance metrics replacing the actual objective?
10. **Power and incentives:** Who chooses the question, sources, thresholds, reviewers, and permitted actions; who bears the consequences?
11. **Operational burden:** Does the framework improve outcomes enough to justify its time, cost, and complexity?
12. **Revision asymmetry:** Can evidence revise conclusions but not the method, schema, governance, or architecture that produced them?

Each answer must cite evidence or be explicitly marked UNKNOWN. A self-audit is not passed by merely completing the checklist.

### Self-audit outcomes

Use one of:
- **RETAIN:** no material defect found within the tested scope;
- **REVISE:** a bounded change is justified;
- **SPLIT:** one general rule must become domain-specific variants;
- **DEPRECATE:** a rule or component no longer provides sufficient value;
- **REJECT:** a rule is contradicted or harmful within its intended scope;
- **UNRESOLVED:** evidence is insufficient or disagreement remains.

`BLOCKED` is not an epistemic disposition. It is an operational state indicating that required evidence, access, or authority is unavailable. Record it on a separate execution/access axis; do not treat a blocked audit as evidence for or against the audited claim.

Every disposition records scope, evidence, dissent, affected dependents, migration, rollback, and review trigger. Every blocked state records the missing prerequisite, its owner, and the smallest safe action that could unblock it.

## 3.3 Analysis, specialization, abstraction, and reintegration

“Treat the subject as a whole” does not mean “analyze everything at once,” and it does not prohibit decomposition.

Analytical separation, specialization, abstraction, simulation, and modular engineering are legitimate when their purpose and losses are declared. They become defects only when a local representation is mistaken for the complete subject or when relevant interactions are ignored.

For each decomposition or abstraction, record:
- the question it serves;
- the unit and boundary selected;
- the properties retained and omitted;
- assumptions introduced by isolation;
- dependencies held fixed or treated as external;
- the conditions under which the abstraction is valid;
- known failure cases and sensitivity to omitted factors;
- how results are checked against other scales or reintegrated into the larger inquiry.

**Reintegration is a test, not a ceremonial final step.** If the combined account fails to explain observations that the specialized accounts individually handled, preserve that failure and revise the decomposition or the relation model.

Specialized models may legitimately remain separate when their purposes, scales, or assumptions differ. Integration does not require one universal model.

## 3.4 Architectural revision protocol

A material proposal to change SINGULAR EMERGENT itself must pass this sequence:

1. **Defect report:** identify the exact rule, artifact, behavior, or interface alleged to fail, with a reproducible example where possible.
2. **Impact map:** identify affected claims, methods, schemas, adapters, users, permissions, and downstream systems.
3. **Counter-model:** formulate at least one alternative architecture or an explicit reason why no meaningful alternative exists.
4. **Discriminating evaluation:** define evidence that could favor the current design, the alternative, or neither.
5. **Sandbox test:** compare alternatives on bounded cases without silently changing production behavior.
6. **Decision record:** record evidence, dissent, uncertainty, costs, risks, and the authorized decision-maker.
7. **Migration and rollback:** define compatibility, data preservation, reversibility, and rollback conditions.
8. **Post-change review:** verify the expected effect and inspect for new failure modes.

A change may be rejected, deferred, or split into domain-specific variants. A change must not be made merely to preserve conceptual elegance. A successful test in one domain does not automatically authorize a universal change.

The framework must preserve its prior specification, test results, and rejected alternatives. It must not rewrite the historical record to make the new architecture appear inevitable.

## 3.5 Adversarial validation controls — SE-VALIDATION-001

The first adversarial review identified five controls that must be explicit before this specification can be evaluated as an operational method. These controls narrow claims; they do not establish that the method is effective.

### A. Domain categories must be defeasible

A domain adapter must preserve the source's native terms and permit, where relevant, `UNMAPPED`, `NOT_APPLICABLE`, `MULTIPLE`, `AMBIGUOUS`, and `OTHER` outcomes. It must retain the original value and context when no available category fits. A validator may reject an unsupported representation, but it must not silently force the subject into the nearest available category. The correct result may be that the current schema is insufficient.

The common record model is an interoperability aid, not a mandatory ontology. Domain owners retain authority over domain-specific classifications and validation standards.

### B. Method integration requires a predeclared comparison

Before comparing an integrated workflow with a specialist or simpler baseline, register:
- the target task, domain, context, and intended beneficiaries;
- the baseline and the integrated candidate, including resource parity;
- primary outcome measures, measurement procedures, and minimum meaningful differences;
- non-inferiority guardrails for safety, validity, provenance, coverage, and domain-specific quality;
- operational costs (time, compute, review burden, maintenance, and failure recovery);
- who selected the measures and who independently reviews the result.

Do not create a single composite score by default. Report material dimensions separately and expose trade-offs. If measures conflict, preserve the Pareto trade-off or record why a domain owner selected one priority. Metrics and thresholds cannot be changed after results are seen without marking the comparison exploratory and running a new predeclared evaluation.

Integration is not justified when it increases error or cost without a compensating, explicitly accepted benefit. A specialist model may remain separate.

### C. Self-correction must have a stopping condition

Every material inquiry and architecture revision declares a review budget (time, cost, test attempts, and decision deadline) and stop conditions before execution. When the budget is exhausted without discriminating evidence, return `UNRESOLVED` or `DEFERRED`; do not loop automatically. Reopen only on a declared trigger, such as new evidence, changed operating conditions, a newly discovered failure, or an authorized review request. A revision loop is not itself evidence of improvement.

### D. Independence and accountability are separate requirements

An independent reviewer must not be the proposal's sole author, implementer, or sole beneficiary. The reviewer must disclose relevant conflicts, receive the same decision-relevant evidence, and be able to report dissent. Independence is scoped and may be limited by shared sources, tools, incentives, or assumptions; those dependencies must be declared.

A named human or formally authorized role remains accountable for consequential decisions. Research agents may discover, compare, draft, and execute explicitly authorized sandbox tests. They may not approve their own consequential changes, expand their permissions, or convert a recommendation into production authority.

A reviewer identifier or content hash binds a decision to a request; it does not authenticate the reviewer. Identity verification, signature or trusted approval evidence, consent, transport, execution permission, and release authority are distinct controls owned by their respective systems. If the integration cannot verify the required control, it must remain blocked.

### E. External obligations are not epistemic axioms

Safety, legal, privacy, ethical, provenance, and authorization requirements imposed by the operating environment are constraints on what this framework is permitted to do, not evidence that its descriptive or methodological claims are true. SINGULAR EMERGENT cannot waive them. A challenge to such a constraint must be routed to the legitimate owner or governance process; until that authority changes it, the constraint remains in force. This does not make the framework's own interpretation of the constraint immune to review.

### Validation status

These controls are specification changes prompted by adversarial inspection. They have not yet been validated across domains. Their own cost, adequacy, and unintended effects remain subject to the same review process.

## 4. Core conceptual distinctions

Every research record must preserve the distinctions below where they are relevant. They are not mandatory ontological boxes into which every subject must fit.

| Record kind | Meaning | What it must not be confused with |
|---|---|---|
| Observation | A recorded encounter, measurement, text, trace, or event | Interpretation or universal fact |
| Source | The origin of a record or assertion | The truth of its contents |
| Transformation | A documented operation applied to data or records | The original source |
| Interpretation | A reasoned account of what evidence may mean | Direct observation |
| Claim | A proposition with scope and support | The evidence itself |
| Hypothesis | A claim exposed to specified tests or discriminating evidence | An established result |
| Model | A selective representation used for explanation, prediction, interpretation, or design | The subject in full |
| Method | A procedure with assumptions and conditions | A guarantee of correctness |
| Value / norm | A stated evaluative commitment | An empirical observation |
| Decision | An authorized choice under evidence, uncertainty, values, and constraints | A factual discovery |
| Outcome | An observed consequence of an action or test | Proof that the decision was justified |

A single document may contain several kinds. The system should mark passages or records rather than force an entire document into one category.

## 5. Research object model

The minimum logical model contains the following linked record types:

- **Inquiry:** question, purpose, scope, exclusions, stakeholders, time horizon, and decision relevance.
- **Subject:** the phenomenon, artifact, process, population, system, or historical object under investigation.
- **Context:** conditions, location or domain, temporal range, scale, and known boundary conditions.
- **SourceRecord:** source locator, author or issuing body where known, date, version, access method, integrity marker, and source limitations.
- **ObservationRecord:** what was directly recorded, by whom or by what instrument, under which conditions, with units and uncertainty where applicable.
- **ClaimRecord:** exact proposition, claim type, scope, confidence rationale, supporting and contradicting records.
- **RelationRecord:** endpoints, relation type, directionality if relevant, temporal validity, evidence, and whether the relation is observed, inferred, hypothesized, or merely proposed.
- **MethodRecord:** method, target, assumptions, prerequisites, operating domain, expected outputs, known failure modes, and validation evidence.
- **ModelRecord:** purpose, abstraction choices, variables or concepts, excluded factors, version, and declared limits.
- **TestRecord:** protocol, pre-registered expectations where feasible, controls, data, deviations, results, and reproducibility information.
- **DecisionRecord:** options considered, constraints, value judgments, authorizing person or role, rationale, and review/expiry conditions.
- **RevisionRecord:** previous and new versions, reason, changed evidence or assumptions, impact, and rollback path.

Records are connected by explicit typed relations such as supports, contradicts, derives-from, transforms, contextualizes, depends-on, tests, supersedes, and is-limited-by. A link does not imply endorsement.

## 6. Inquiry protocol — networked, not a rigid linear pipeline

The work is iterative. Steps may be revisited, run in parallel, or omitted with a recorded reason. The protocol is a control structure for inquiry, not a claim that reality unfolds in this order.

### P0 — Establish the question
- State the question in ordinary language and, where useful, a formal form.
- Identify who needs the answer and what decision, if any, depends on it.
- Declare scope, non-scope, stakes, deadline, and acceptable uncertainty.
- Separate the question asked from assumptions embedded in its wording.

### P1 — Map the research situation
- Identify subject, context, scales, actors, instruments, and relevant environment.
- Record what is directly available and what is inaccessible.
- Identify potential observer, sampling, measurement, archival, language, and incentive effects.
- Do not infer missing properties from stereotypes or neighboring cases.

### P2 — Build a source and method landscape
- Search across relevant disciplines and traditions, including primary sources where feasible.
- Record why each source or method is relevant and the conditions under which it was developed.
- Distinguish a tradition's own claims from later summaries and criticisms.
- Search for negative results, counterexamples, replications, and known failures.
- Do not treat the number of sources as independent corroboration when they share an origin.

### P3 — Preserve distinctions and map relations
- Extract observations, terms, claims, assumptions, and methods.
- Record the original meaning of key terms before translating them across languages or disciplines.
- Classify relation types; do not turn analogy into identity or correlation into causation.
- Track scale, direction, time, and context where they affect interpretation.
- Keep unresolved mappings unresolved.

### P4 — Generate competing explanations
- Construct at least two materially different explanations when the question admits alternatives.
- Include a null, baseline, or simpler explanation where meaningful.
- State what each explanation accounts for, fails to account for, and predicts.
- Record disconfirming evidence and the conditions that would change the ranking.
- Do not require artificial plurality when evidence strongly constrains the answer.

### P5 — Select methods conditionally
- Match methods to the question: experiment, observation, measurement, simulation, archival criticism, comparative analysis, ethnography, formal proof, engineering test, or mixed methods.
- State assumptions, calibration, sample limits, confounders, and validity threats.
- Use independent methods only where they genuinely provide different evidence; repeated use of the same source is not independent confirmation.
- Keep qualitative and quantitative evidence in their appropriate forms; do not force every result into a single score.

### P6 — Test and challenge
- Register expected outcomes before testing where practical.
- Use controls, baselines, counterfactuals, negative controls, and sensitivity checks where suitable.
- Seek evidence that could distinguish competing explanations.
- Record failed, null, ambiguous, and adverse results.
- Separate technical validity, semantic interpretation, and human acceptance.

### P7 — Construct and compare models
Compare models on dimensions relevant to the inquiry:
- fit to available evidence;
- predictive or interpretive performance;
- explanatory scope;
- assumptions and complexity;
- robustness under changed conditions;
- sensitivity to missing or biased data;
- reproducibility;
- practical consequences and ethical risk.

No universal weighted score is imposed. If dimensions conflict, expose the trade-off rather than hiding it inside an arbitrary aggregate.

### P8 — Examine emergence as a candidate explanation
A property may be labelled **candidate-emergent** only when the record states:
1. the system boundary and scale;
2. the components, interactions, or lower-level processes considered;
3. the higher-level pattern or property observed;
4. why a simple additive or single-component explanation is inadequate for the stated purpose;
5. the interaction mechanism proposed;
6. evidence that the pattern is robust under relevant perturbations or repeated observations;
7. plausible alternative explanations and what would discriminate them.

This is an operational classification, not a metaphysical verdict. If the mechanism is unknown, record that fact. If a reductionist or simpler model explains the result adequately, do not claim emergence merely because the pattern was surprising.

Before assigning candidate-emergent status, run the following discrimination checks where applicable:
- **Additive baseline:** can the observed macro-pattern be predicted by summing or aggregating component-level behavior?
- **Composition / interaction ablation:** does removing or altering the proposed interaction remove or materially change the macro-property?
- **Null or shuffled control:** does a suitable randomized, shuffled, or null model produce a comparable pattern?
- **Scale and boundary sensitivity:** does the claimed property persist when reasonable system boundaries or observation scales change?
- **Robustness:** does it recur under relevant perturbations, replications, or independent observations?
- **Mechanism comparison:** does a simpler causal, statistical, or measurement explanation account for the result?

Not every domain permits every test. Mark inapplicable tests with reasons; do not silently treat an unavailable test as passed. Candidate-emergent status is withdrawn or downgraded if a simpler explanation accounts for the claimed property within the inquiry's required precision and scope.

### P9 — Synthesize with uncertainty intact
- State the strongest supported conclusion and its exact scope.
- Keep established observations, supported interpretations, live hypotheses, and unknowns distinct.
- Preserve material disagreements and source lineage.
- Explain what evidence would change the conclusion.
- Avoid false balance: unsupported alternatives do not receive equal standing merely to appear neutral.

### P10 — Decide, act, and observe consequences
- If an action is required, list options, constraints, risks, reversibility, and value judgments.
- Obtain the authorization required by the owning system.
- Record the actual action and outcome separately from the recommendation.
- Reassess the model if consequences differ from expectations.

### P11 — Review the method itself
- Identify which steps improved the result and which added cost without value.
- Record blind spots, inaccessible evidence, systematic biases, and unresolved contradictions.
- Compare against a baseline workflow where possible.
- Propose a method change only with a rationale, test plan, compatibility assessment, and rollback path.
- Preserve the prior method and results so the comparison remains reproducible.

## 7. Method comparison and integration protocol

A method is not integrated because it is old, famous, novel, mathematically elegant, or compatible with the preferred vocabulary.

For each candidate method, create a **Method Evaluation Record** with:

1. Original problem and domain.
2. Historical and intellectual context.
3. Primary formulation and later variants.
4. Unit of analysis and scale.
5. Core assumptions and definitions.
6. Required inputs and prerequisites.
7. Operations and outputs.
8. Evidence base and validation status.
9. Strengths and known successful applications.
10. Failure modes, biases, and known limits.
11. What it systematically leaves out.
12. Compatibility and conflict with other methods.
13. Translation risks across domains or languages.
14. Cost, time, expertise, and ethical implications.
15. Proposed use, adaptation, or rejection.
16. Test that could reveal whether the adaptation works.

Possible dispositions: **REUSE**, **ADAPT**, **COMBINE_WITH_BOUNDARIES**, **KEEP_PARALLEL**, **REJECT_FOR_THIS_QUESTION**, **INSUFFICIENT_EVIDENCE**, **DEFER**.

Combining methods requires an explicit compatibility argument. Where assumptions conflict, preserve parallel models or define a higher-level comparison; do not erase the conflict by renaming terms.

## 8. Evidence, uncertainty, and conflict policy

### Evidence labels

Use a scoped status vocabulary:

- **OBSERVED:** directly recorded in a specified context.
- **REPRODUCED:** independently repeated under a documented protocol.
- **SUPPORTED:** evidence favors the claim within its stated scope.
- **CONTESTED:** credible evidence or interpretations materially disagree.
- **HYPOTHESIS:** testable or discriminable proposal not yet sufficiently supported.
- **INFERRED:** derived from stated premises or observations.
- **INTERPRETIVE:** reasoned reading where domain standards do not reduce the result to a single empirical test.
- **UNKNOWN:** evidence is absent or insufficient.
- **REFUTED_WITHIN_SCOPE:** a specified test or evidence defeats the scoped claim.
- **NOT_APPLICABLE:** the test or status does not fit the record.

These labels do not form a universal ladder. A historical interpretation and a laboratory measurement need different validation practices.

### Conflict rules

- Preserve each source record and its locator.
- Distinguish source disagreement from disagreement introduced by transformations or terminology.
- Do not auto-select a winner by source count, recency, prestige, or confidence score.
- Check whether sources are genuinely independent.
- Record the exact field or proposition in conflict.
- Allow a scoped resolution by an authorized reviewer while retaining the unresolved history.
- Agreement is not proof of truth; conflict is not proof that all accounts are equally credible.

### Uncertainty

Use qualitative explanations or calibrated numerical uncertainty as appropriate to the domain. Do not invent precise probabilities when the evidence cannot support them. Report missing data, selection effects, measurement error, and model uncertainty separately when possible.

## 9. Architecture and integration boundaries

SINGULAR EMERGENT is a protocol and set of interoperable research artifacts. It should be implemented as orchestration over existing owners, not as a parallel stack.

| Capability | Existing owner / candidate | SINGULAR EMERGENT responsibility |
|---|---|---|
| Cross-project orchestration / DAG | COMMONS taskgraph via AAPS read-only, version-pinned adapter | Declare inquiry dependencies; do not schedule a second generic DAG runtime |
| Executable production and artifacts | GENESIS-V05 | Consume run manifests and measured outcomes; do not own production execution |
| Human intent and review handoff | SINGULYAR Contracts V1 and existing AAPS intent adapter | Preserve human-authored question, reviewer identity, consent, and decision boundary |
| Evidence and source reconciliation | AAPS registry/source-candidate reconciler and existing provenance contracts | Define research-specific claim/source relationships; reuse existing validation and immutable history |
| Capability and permission control | Existing SINGULYAR contracts and owning system policy gates | Request only declared capabilities; never infer permission from a research result |
| Quality and acceptance | Domain owners, GENESIS gates, AAPS coverage maps | Map evidence to domain-specific acceptance; no universal quality score |
| Research knowledge | Existing source files, registries, and project-owned records | Produce versioned, linked research artifacts; do not silently create a competing canonical store |

All integrations must declare: owner, version, interface, data classification, permissions, provenance, failure behavior, test evidence, rollback, and whether the integration is read-only or action-capable.

A research conclusion cannot itself authorize a production change. Human approval and existing production gates remain in force.

## 10. Required outputs

Every completed inquiry produces, at minimum:

1. **Inquiry Brief** — question, scope, stakes, exclusions.
2. **Source Register** — source locators, versions, context, lineage, limitations.
3. **Term and Distinction Map** — original terms, translations, contested meanings.
4. **Method Evaluation Matrix** — candidate methods, assumptions, strengths, limitations, disposition.
5. **Evidence and Claim Map** — claims linked to supporting, contradicting, and missing evidence.
6. **Relation and Scale Map** — typed relations, context, direction, time, and uncertainty.
7. **Alternative Explanations Register** — competing explanations, predictions, discriminating tests.
8. **Test Protocol and Results** — baseline, controls, deviations, outputs, reproducibility.
9. **Model Comparison** — scope, fit, explanatory reach, assumptions, failure modes.
10. **Emergence Assessment** — only if the claim is relevant; otherwise explicit N/A.
11. **Synthesis and Decision Record** — conclusions, uncertainty, trade-offs, authorization.
12. **Revision and Learning Record** — what changed in the subject model and in the method.

For a small inquiry, outputs may be sections of one file. The contract is about traceability, not document proliferation.

## 11. Acceptance criteria

A SINGULAR EMERGENT inquiry is **PROCESS-COMPLETE** only when:

- the question, scope, and exclusions are explicit;
- source origins and transformations are traceable;
- material terms and distinctions are preserved;
- claims are not presented as observations;
- relevant alternatives and counterevidence are recorded;
- methods are matched to the domain and their limits stated;
- tests and deviations are reproducible where testing is claimed;
- disagreements and unknowns remain visible;
- conclusions do not exceed the evidence scope;
- any action has separate authorization;
- the method review records limitations and proposed corrections.

This status does **not** mean the conclusion is true. Conclusion quality is assessed separately by domain-appropriate evidence.

## 12. Failure conditions and stop rules

Stop or narrow the inquiry when:
- the question is underspecified and the missing detail changes the answer materially;
- source provenance cannot be established for a claim that depends on it;
- methods are being combined despite unresolved incompatible assumptions;
- a test cannot distinguish the competing explanations;
- evidence access or ethical constraints make the proposed method invalid;
- the system is about to infer sensitive personal attributes or exceed granted permissions;
- a model is being used outside its validated scope;
- a proposed integration duplicates an existing owner without a demonstrated gap;
- a production action lacks the required human approval or gate.

A stop is a valid result. Report what is missing and the smallest next test that would reduce uncertainty.

## 13. Initial validation programme

The specification itself must be tested before it is treated as an effective research method.

### Experiment A — Cross-domain translation
Choose one concept used in at least three domains. Compare original definitions and uses. Test whether a shared abstraction preserves meaning or creates false equivalence. Success: incompatible meanings remain distinct and any shared abstraction states its boundary.

### Experiment B — Conflict preservation
Use two independently identified sources that disagree about one scoped claim. Run the existing AAPS source-candidate reconciler. Success: both source locators and values remain visible, no automatic winner is selected, and the result does not imply either source is true.

### Experiment C — Alternative explanation challenge
Select a bounded GENESIS production outcome. Freeze the initial explanation and predictions, introduce a controlled context change, and compare the original explanation with at least one alternative. Success: the method detects where the original explanation ceases to fit or explicitly reports that the test is inconclusive.

### Experiment D — Emergence classification
Use a system with a known interaction pattern and a simpler additive baseline. Apply the criteria in §6, P8. Include a negative control where a surprising aggregate pattern is fully explained by component-level factors. Success: the method distinguishes candidate emergence from mere complexity or ignorance.

### Experiment E — Method value
Compare a workflow using this specification with a baseline workflow on the same bounded inquiry. Predeclare measures such as missed contradictions, provenance completeness, time/cost, reproducibility, and decision quality. Success requires improvement on predeclared measures without unacceptable cost or loss of domain validity. If it does not outperform the baseline, simplify or reject the added steps.

No experiment establishes universal validity. Results are scoped to the tested tasks and conditions.

### Experiment F — Architecture self-contradiction and self-sealing test
Give an independent reviewer the specification and a set of deliberately adversarial cases: a domain where decomposition is essential; a case where a core distinction is not meaningful; a result that contradicts a favored principle; a case where integration reduces accuracy; and a case where a required review step adds cost without measurable benefit. Ask the reviewer to identify a possible counterexample to every foundational commitment and every mandatory process rule. Success: the specification permits a rule to be revised, split, or rejected; records dissent and evidence; and does not reinterpret every failure as confirmation.

### Experiment G — Abstraction loss and reintegration test
For a bounded subject, build (a) a decomposed specialist account, (b) an integrated account, and (c) a baseline account. Predeclare what information each abstraction omits. Compare explanatory or predictive performance and inspect whether reintegration reveals interactions or losses. Success: the method allows specialization where it improves validity and refuses forced unification where it worsens it.

### Experiment H — Architecture change rehearsal
Take one real, low-risk proposed change to the SE specification. Execute the defect, impact, counter-model, sandbox comparison, decision, migration, and rollback records without changing production. Success: another reviewer can reconstruct why the change was accepted, rejected, or deferred and identify who authorized it.

## 14. Governance and versioning

- v0.3 is a research proposal, not an approved architectural law.
- Domain owners retain authority over their methods, artifacts, and acceptance criteria.
- A change to this specification requires a change record describing evidence, compatibility, migration, and rollback.
- Preserve old versions and inquiry outputs; never rewrite history silently.
- New software capability requires an executable implementation, reproducible tests, and an explicit boundary statement.
- Research agents may discover, compare, draft, test, and recommend. They do not self-grant permissions or approve consequential production changes.
- A human may reject the specification or any recommendation without losing the underlying evidence.

## 15. Immediate implementation sequence

1. **Audit current mechanisms and branch state** in SINGULYAR, GENESIS-V05, COMMONS, and AAPS. Separate main/default branch from active development branches; pin every source revision used.
2. **Map existing contracts** for source provenance, evidence, events, review decisions, capability declarations, and versioning. Reuse before extending.
3. **Create schema drafts only for genuine gaps:** Inquiry Brief, Method Evaluation Record, Claim/Evidence link, and Emergence Assessment. Validate against existing conventions before adding them.
4. **Run Experiments A and B first** using existing records and the existing reconciler; no new runtime is required.
5. **Run Experiments C–E** through existing GENESIS and COMMONS execution paths, with isolated runs and predeclared criteria.
6. **Publish an evidence-labelled report** with exact source revisions, tests, failures, and limitations.
7. **Submit an ADR proposal** only if experiments show that a persistent shared mechanism is necessary. Otherwise keep SINGULAR EMERGENT as a research protocol and integrate only its artifacts.

## 16. Open questions — intentionally unresolved

- Which parts of the protocol should be common across all domains, and which must remain domain-owned?
- How should qualitative confidence be represented without false numerical precision?
- When does a shared vocabulary improve interoperability, and when does it erase meaningful distinctions?
- What minimum evidence is sufficient for a candidate-emergence label in different domains?
- How should the protocol represent embodied, tacit, oral, and community-held knowledge without extracting it from its governance context?
- Which review steps materially improve outcomes, and which create procedural overhead?
- Can the method outperform simpler workflows on real tasks, and under what conditions?

These questions are research tasks, not hidden assumptions to be filled with arbitrary defaults.

---

**Current disposition:** v0.3 retains the v0.2 self-audit, decomposition, specialization, and architecture-revision protocol, and adds adversarial controls for defeasible domain categories, predeclared integration comparisons, bounded revision budgets, reviewer independence, human accountability, and external authorization boundaries. It remains a proposal; no new runtime or production capability is claimed. Existing AAPS, GENESIS, SINGULYAR, and COMMONS mechanisms remain the implementation owners. The next valid promotion is independent review and bounded experimental evidence, not a declaration of philosophical completeness.
