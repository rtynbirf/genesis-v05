# Agent Contract — GENESIS Production Cycle 001–212

## Authority and scope
The only authoritative wording is `SOURCE_ITEMS_001_212.md`, copied from the user's Library source. The complete catalogue contains 1,585 numbered positions; this implementation tranche contains positions 1–212. The source text wins over inferred names, summaries, chat paraphrases, and agent assumptions.

## Stable identity
- Item ID: `GEN-PROD-NNN`, where NNN is the zero-padded original source number.
- Preserve the original integer as `source_number`.
- Never renumber an item when work is split between agents.
- Stage ID is derived from the explicit source stage map in `agent_work_packages.json`, not by dividing by a fixed batch size.

## Implementation disposition
- `IMPLEMENTED`: executable behavior and tests exist.
- `HUMAN_GATE`: a person must decide; machine prepares evidence and validates the decision record.
- `NOT_APPLICABLE_WITH_REASON`: only where the project profile makes the item genuinely irrelevant; reason and approver required.
- `BLOCKED_WITH_EVIDENCE`: a concrete dependency or capability prevents execution; include reproduction and unblock path.
- `NOT_STARTED`: default; never counted as completed.

## Per-item contract
Each item declares exact source title and source hash; purpose and operation type; required/optional inputs with schemas; outputs and artifact paths; dependency IDs (DAG); algorithm/decision logic; validation and acceptance criteria; failure modes and retry policy; profile applicability (LITE/STANDARD/STUDIO) and MoSCoW priority; human review/approval role and conditions; provenance (agent, model/tool version, commit, timestamp).

## Code requirements
- Python 3.12+, standard library unless a dependency is justified and pinned.
- Pure/deterministic functions where possible; side effects isolated behind adapters.
- Typed inputs/outputs; JSON Schema or equivalent runtime validation.
- No credentials, secrets, or private data in artifacts.
- Network access is an adapter capability, not hidden inside a classifier.
- External research records URL, publisher, access date, relevant claim, rights/license status and confidence. Never invent sources.
- Generative assets record model/provider/version, prompt version, seed where supported, reference asset IDs and human approval.
- Never claim an external model was invoked unless run evidence proves it.

## Evidence contract
Each completed item must provide a manifest with `item_id`, `source_number`, exact `source_title`, `source_sha256`, disposition, implementation/spec/tests paths, test result, output paths and actual SHA-256 hashes, dependencies, human approval where applicable, agent/run ID and full commit SHA. Placeholders are not evidence.

## Human decision boundaries
Agents may propose, prepare, compare and validate. They may not silently approve project greenlight, concept, story, character identity/style, age suitability or sensitive educational/factual claims, rights/consent/voice likeness, budget or schedule exceptions, or final creative gates. Approval records identify an authorized human, timestamp, decision scope, source/artifact version and rationale. The system records an attestation; it must not claim cryptographic identity verification unless it exists.

## Branch and ownership
- One WP issue → one agent → one feature branch → one PR.
- Branch naming: `agent/wpNN-short-name`.
- Do not commit directly to `main` or the integration branch.
- Do not edit files owned by another WP.
- INT alone owns `engine.py`, `ALGORITHM_REGISTRY.json`, dependency overlay and workflow files.
- Request interface changes from INT; do not make competing shared-file edits.

## PR checklist
- [ ] Exact source IDs and wording checked.
- [ ] No duplicate item or output path.
- [ ] Spec, code, examples and tests included.
- [ ] Tests pass.
- [ ] Dependencies validated and acyclic.
- [ ] Evidence manifest uses real hashes and commit SHA.
- [ ] Human gates are explicit and fail closed.
- [ ] No unrelated scope or generated junk.