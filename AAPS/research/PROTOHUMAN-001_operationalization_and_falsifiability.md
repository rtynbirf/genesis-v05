# PROTOHUMAN-001 — Operationalization & Falsifiability Map

**Status:** RESEARCH-TO-RUNTIME MAPPING · NO CLAIM OF MACHINE CONSCIOUSNESS  
**Canonical workspace:** `rtynbirf/genesis-v05/AAPS/`  
**Source model:** conversation attachment “СИНГУЛЯРНОЕ СТАНОВЛЕНИЕ” (subject, reality, experience, distinction, meaning, model, action, transformation, reflection, distributed interaction, authorship).

## 1. Decision

Do not create a “Protohuman engine”. Treat the Protohuman model as a research lens over capabilities already owned by GENESIS-V05 and SINGULYAR. Promote a capability only when an executable behavior, a reproducible test and a falsifiable boundary are all present.

The model concerns human/subject becoming. Existing software mechanisms can operationalize selected functional analogues; they do **not** establish subjective experience, consciousness, personhood, intention in the human sense, or moral agency.

## 2. Evidence-labelled mapping

| Model dimension | Existing owner / evidence | Current disposition | What is not established |
|---|---|---|---|
| Reality and environment | GENESIS-V05 runtime artifacts, real media workers and ffprobe/visual QA; `test_one_run_real_media_v07.py`, `visual_qa_v09.py` | BOUNDED_EXECUTION_AND_MEASUREMENT | Contact with the full external world; semantic truth |
| Experience / perception | SINGULYAR Scene 32 receives songId, stage time and normalized energy; AAPS WM-012/WLD-023 are research dossiers | PARTIAL_INPUT_ADAPTATION | Subjective experience or general multimodal perception |
| Distinction | `creative_discovery_v10.py`: candidate axes, Hamming-distance separation, explicit rejection reasons | EXECUTABLE_STRUCTURAL_DISTINCTION | Human-like salience, understanding or semantic discrimination |
| Meaning | SINGULYAR S32 authored script/meaning/ dramaturgy profile; human-authored intent enters GENESIS | HUMAN_AUTHORED_MEANING_WITH_RUNTIME_CARRIAGE | Autonomous meaning creation or validated interpretation |
| Model formation | `planner_v06.py`, process ontology, world/narrative research dossiers | PARTIAL_STRUCTURED_MODELLING | A persistent, empirically validated world model |
| Action and choice | `intent_runtime_v08.py`, `genesis_pipeline_v07.py`, `real_video_runtime_v08.py` | BOUNDED_INTENT_TO_ARTIFACT_EXECUTION | Unrestricted autonomous action or production authorization |
| Self/environment transformation | `operator_space_v06.py` replans against measured outcomes; `meta_operator.py` composes operators | EXECUTABLE_RULE_REPLANNING | Development of a human-like subject or guaranteed beneficial growth |
| Reflection and audit | `witness_v05.py`, independent replay of claims and event-chain checks | BOUNDED_INDEPENDENT_CHECKS | Independence from all shared assumptions or complete epistemic validation |
| Distributed interaction and authorship | `distributed_v09.py`; SINGULYAR human-review intent adapter in AAPS | PARTIAL_DISTRIBUTED_EXECUTION_AND_REVIEW_HANDOFF | Cross-host guarantees, connected SINGULYAR transport, collective subjectivity |

Statuses are deliberately scoped. “Not established” is not equivalent to “does not exist”; it means this inspected evidence does not justify the stronger claim.

## 3. Ownership boundaries

- **GENESIS-V05** owns executable operator composition, planning, runtime, artifact storage, run manifests and Witness verification.
- **SINGULYAR** owns its authored creative semantics, human-facing interaction and its source contracts. The S32 production work in PR #280 was merged into `rumu` (merge commit `25ea50330164a045837efa998e21b17337bbcca1`). This confirms that integration landed; it does not establish a complete AAPS production organism or a finished GENESIS runtime.
- **AAPS** owns cross-system mapping, animation-production contracts and evidence-labelled integration. Its GENESIS snapshot is read-only; its SINGULYAR review-intent adapter does not send messages, grant capabilities, execute actions or release artifacts.
- **“Проточеловек” / СИНГУЛЯРНОЕ СТАНОВЛЕНИЕ** remains the research object and hypothesis. It does not own a runtime and must not be used as a claim that the software is conscious.

No new generic scheduler, world database, evidence ledger, communication transport or “human engine” is authorized by this map.

## 4. First falsifiable experiment

**Question:** Does a system combining authored meaning, multiple distinguishable interpretations, bounded execution and independent review preserve the original intent better than a single-path baseline when the input context changes?

Protocol:
1. Freeze one human-authored Intent, its constraints and acceptance criteria; record source revision and hashes.
2. Produce at least three structurally distinct candidate interpretations with Creative Discovery. Record every rejected candidate and reason.
3. Before execution, register predictions for each candidate against a held-out context change. Do not revise predictions after seeing outcomes.
4. Execute only the selected, explicitly authorized candidate through the existing GENESIS pipeline in an isolated run; preserve the run manifest and artifact hashes.
5. Have Witness re-check the declared structural claims and exact artifact binding. Obtain separate human review for semantic fidelity; do not infer it from technical PASS.
6. Run a baseline with the same Intent and resources but without candidate comparison. Compare predeclared measures and costs.
7. Attempt refutation: change one context variable, introduce a contradictory source, and test whether the system preserves uncertainty or silently rewrites meaning.

**Success is not “the system made something.”** Success requires a measurable improvement over baseline on predeclared criteria, no loss of provenance/authorial boundaries, and a result that survives independent review. A failed or inconclusive result is retained.

## 5. Acceptance and stop conditions

- No claim of consciousness, subjective experience or personhood from functional tests.
- No capability is labelled implemented solely because a research dossier or interface exists.
- Human meaning, approval and production authorization remain human-owned where contracts require them.
- Unknown, partial, contradictory and failed outcomes remain distinct.
- The experiment is reproducible from the recorded Intent, source revisions, worker versions, run manifest and exact output hashes.
- If the candidate method does not outperform the baseline, reject the claimed added capability or narrow its scope.

## 6. Immediate engineering priority

Do not add another engine. The existing AAPS adapter provides an artifact-bound local review-declaration round trip, but its reviewer label and public SHA-256 binding do not authenticate the reviewer. A code-path defect previously allowed a caller who supplied the assigned reviewer string to emit the token consumed by GENESIS `required_approvals`.

The adapter is now fail-closed: an `APPROVED` value is retained as an `UNAUTHENTICATED_DECLARATION`, emits no `approval_evidence`, and cannot satisfy GENESIS execution approval. This is the honest current boundary, not a completed identity integration.

Next, inspect and verify the existing canonical identity/authority mechanisms and their trust roots. Only a cryptographically authenticated, scope-bound attestation from a trusted source may later be adapted into the existing approval input. Until that path is independently verified, review declarations remain non-authorizing. No transport or release authority is inferred from an approval envelope.


## 7. First bounded experiment — observed

Follow-up implementation: [PR #303](https://github.com/rtynbirf/genesis-v05/pull/303).

Exact experiment HEAD:
`4985255ce0a0a3a802c68e28ef644116c9c5dc2f`

Observed checks:
- Existing single-path candidate was eligible before the pre-registered context perturbation.
- Adding `объект` to `must_not_say` rejected that frozen candidate for the declared reason.
- Existing multi-candidate search retained and selected another structurally eligible candidate.
- Adversarial negative control: two different axis identifiers with identical pitch and beats can both survive Hamming-based diversity selection.
- The engine now labels this assurance `STRUCTURAL_AXIS_DISTANCE_ONLY`; semantic equivalence is explicitly not checked.

Exact-HEAD CI:
- `genesis-v05-watch` run [52265669051](https://github.com/rtynbirf/genesis-v05/actions/runs/52265669051): SUCCESS.
- Creative Discovery: 21/21 tests PASS, including both new experiment tests.
- Agent PR gate [52265675501](https://github.com/rtynbirf/genesis-v05/actions/runs/52265675501): SUCCESS.

**Interpretation:** the first pilot supports only a narrow claim: multi-candidate structural search can recover feasibility after one synthetic hard-constraint change. The adversarial case falsifies any stronger interpretation of Hamming distance as semantic novelty. No human semantic fidelity, subjective experience, consciousness, generalized robustness or production quality is established.

**Next experiment:** replace synthetic source locators with independently fetched and verified source bytes, then test whether the existing trust mechanisms can establish source identity, authorization scope, revocation state and a checkpoint outside the source custodian's control. Until that is demonstrated, the reconciler's conflict preservation remains a structural result over supplied declarations. Human semantic review remains separate.


## 8. Review identity boundary hardening — PR #306

A self-audit found that the adapter could turn a caller-supplied `reviewer_id` plus a public binding digest into the token consumed by GENESIS `required_approvals`. This was inconsistent with the documented boundary: the adapter did not authenticate reviewer identity.

The existing adapter was hardened in place (schema 0.3.0):

- An `APPROVED` input is retained as `UNAUTHENTICATED_DECLARATION`.
- The adapter emits an empty `approval_evidence` list for both decisions.
- The envelope state is `не подтверждено`, not `готово`.
- The GENESIS integration regression now proves that this declaration blocks before the worker executes.
- The reviewer label, evidence references and binding hash remain declarations; none is an identity credential.

The SINGULYAR adapter workflow passed on PR HEAD `fd0bf013a8e271f73b630f0a9e8c39e97baf82d4` (run `52272297329`). The full repository watcher and PR gate were still running when this note was written.

**Interpretation:** this closes an authorization fail-open path in the AAPS adapter. It does not authenticate a reviewer or complete the trust integration. Next: reuse and verify an existing canonical identity/authority path; do not create a second passport, trust store or authority registry. Until then, no adapter-produced review declaration may satisfy a GENESIS approval gate.

**Remaining end-to-end limitation:** the existing `intent_runtime_v08.execute_intent()` still accepts `approval_evidence` as a caller-supplied set. The adapter no longer emits a token, but a caller that can invoke the runtime directly could still inject a matching string. Therefore the GENESIS approval boundary itself is not authenticated yet. This must be closed in the existing runtime/trust integration owner path (PR #291), not by adding a second AAPS runtime. Until that is done, human approval is NOT_AUTHENTICATED for production purposes and must not authorize consequential execution.
