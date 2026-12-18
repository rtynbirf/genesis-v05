# GitHub governance rollout: main + agent identities

Status: implementation proposal on branch `governance/mandatory-agent-pr-gate`.
This document is not evidence that repository settings have already been changed.

## 1. Main branch ruleset

Current observed state (2026-12-18):
- Default branch: `main`.
- Ruleset `29481864` is active and targets the default branch.
- That ruleset currently contains only `deletion` and `non_fast_forward`.
- The legacy branch-protection endpoint reports `enabled: false`; its status checks are empty.
- Therefore, the active ruleset does NOT yet require PRs, approvals, or CI checks.

Required settings for the existing default-branch ruleset:
1. Require a pull request before merging.
2. Require at least one approval from someone other than the PR author.
3. Dismiss stale approvals when new commits are pushed.
4. Require conversation resolution.
5. Require status check `agent-pr-gate` (the job name in
   `.github/workflows/apo-chemu-agent-pr-gate.yml`).
6. Require the branch to be up to date before merging.
7. Keep deletion and non-fast-forward restrictions.
8. Set bypass actors to none (including repository administrators), unless an
   explicitly documented break-glass procedure is approved.

Do not mark `agent-pr-gate` required until the updated workflow has completed
successfully on a PR and GitHub exposes the exact check name. The workflow change
in this branch makes the job run on every PR, rather than leaving the job skipped
for non-agent branches. Agent-specific policy checks still apply to `agent/*`
and `review/*` branches.

## 2. Agent identity: move from labels to authenticated principals

Branch names and commit trailers are metadata, not authentication. They remain
useful for routing work but must not be trusted as proof of role.

Recommended trust boundaries:
- Executor GitHub App: may create/update feature branches and PRs; no bypass of
  main rules; no administration permission.
- Reviewer GitHub App: may read source and submit a review/verdict; no contents
  write permission and no ability to change executor branches.
- Release GitHub App: separate identity, enabled only after independent
  acceptance; narrowly scoped release/tag permissions; no ruleset bypass.

Install the Apps only on the repositories they need. Use separate private keys
and installation tokens. Store private keys as GitHub App credentials in the
maintainer-controlled secret store; never commit them or place them in workflow
logs. Use immutable App IDs / actor logins in the role-to-principal registry.
A branch name or `Agent-Role` trailer must never substitute for the actor check.

### Migration constraint

The current review protocol stores a verdict JSON through a `review/*` PR and
uses a role parsed from its branch name/trailer. It is not yet cryptographically
bound to a distinct GitHub App principal. Until reviewer Apps exist and the
gate verifies the authenticated reviewer actor, verdicts are procedurally
independent, not identity-authenticated. Do not describe this as secure
multi-agent authentication.

## 3. G4/G5 acceptance and G6 dependency

`AGENT_WORK_RULES.json` already includes:
- `apo-chemu-001:G4`
- `apo-chemu-001:G5`

Both gates are currently machine `PASS` with `signoff: null`. Their status is
not downgraded: the independent review state remains `in_review`. G6 is blocked
until both reviews are `accepted`.

G4 requires reviewer role `sound_engineer`; the executor role is
`sound_designer`, so the executor cannot self-review. G5 requires an independent
`director_visual_lead` or `child_safety_specialist`.

A review verdict is not a substitute for actual listening/viewing evidence.
The reviewer must inspect the referenced assets and record a checklist and
findings in the review record. No PASS or sign-off may be fabricated.

## 4. Rollout order

1. Merge the workflow and policy changes through a PR.
2. Confirm `agent-pr-gate` succeeds on the PR and appears as a stable check.
3. Add the required rules to the existing main ruleset.
4. Create and install separate Executor and Reviewer GitHub Apps; record their
   immutable App IDs and authenticated actor identities.
5. Update the gate to bind reviewer verdicts to the authenticated App actor;
   reject role claims based only on branch names/trailers.
6. Only then claim authenticated agent separation. Until then, report it as
   pending.

## 5. Safety boundary

No workflow in this repository should attempt to change repository rulesets
using a broad personal access token. Ruleset administration is a maintainer
operation and requires an explicit repository-administration credential.
