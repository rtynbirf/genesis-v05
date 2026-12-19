# Full-cycle Algorithm Contract — 1,585 items

Каждый пункт должен стать исполняемой, проверяемой единицей, а не описательным абзацем.

Обязательные поля: stable ID/source number/title; purpose and measurable outcome; trigger; CORE/STANDARD/FULL applicability; MoSCoW priority; owner/reviewer; typed inputs and validation; artifact dependencies and DAG edges; deterministic algorithm and decision rules; provider/tool adapters; idempotency and side-effect boundaries; typed outputs with version/lineage/hash; QC thresholds and acceptance tests; failure modes and recovery; retry/backoff/iteration budget/stop condition; human approval boundary; provenance and evidence.

Human-only decisions still get executable workflows: prepare options, collect evidence, request authorized approval, validate decision schema, record immutable decision and unlock descendants. An agent must never impersonate an approver.

Statuses: NOT_STARTED, SPECIFIED, IMPLEMENTED, TESTED, ACCEPTED, HUMAN_APPROVAL_REQUIRED, BLOCKED_WITH_EVIDENCE, NOT_APPLICABLE_WITH_REASON. Only ACCEPTED counts as done. Boilerplate and generated skeletons are not implementations.
