# Branch Protection Setup for genesis-v05

**Status:** Ready-to-apply instruction  
**Date:** 2026-12-18  
**Owner:** Repository admin (human)

## Goal

Protect `main` so that:
- Direct pushes to `main` are forbidden.
- Pull Requests are required.
- The check `agent-pr-gate` is **required** to pass before merge.
- At least one independent review is required for production-related changes.

## Recommended Settings (GitHub UI or Rulesets)

### 1. Create a Ruleset (preferred, modern way)

Repository → Settings → Rules → Rulesets → New ruleset

**Ruleset name:** `main-protection`

**Enforcement status:** Active

**Target branches:**
- Include by pattern: `main`

**Rules to enable:**

1. **Restrict deletions** — ON
2. **Block force pushes** — ON
3. **Require a pull request before merging** — ON
   - Required approvals: `1`
   - Dismiss stale pull request approvals when new commits are pushed: ON
   - Require review from Code Owners (optional, if CODEOWNERS exists)
4. **Require status checks to pass** — ON
   - Require branches to be up to date before merging: ON (recommended)
   - Status checks that are required:
     - `agent-pr-gate`   ← **обязательно**
     - (add other existing CI checks that must never be greenwashed)
5. **Require conversation resolution before merging** — ON (recommended)
6. **Do not allow bypassing the above settings** — ON for everyone except repository admins (or make stricter)

### 2. Classic Branch Protection (alternative)

Settings → Branches → Add rule → Branch name pattern: `main`

Enable:
- Require a pull request before merging
- Require approvals: 1
- Require status checks to pass before merging
  - Require branches to be up to date
  - Status checks: `agent-pr-gate`
- Include administrators (optional, stronger)
- Restrict who can push to matching branches

## Why `agent-pr-gate` must be required

Without making the check required, any workflow named `agent-pr-gate` remains only a recommendation.  
Agents (and humans) can still merge while the gate is red or missing.

## After enabling

1. Verify that a PR without a successful `agent-pr-gate` cannot be merged.
2. Document the exact check name in `AGENTS.md` / production rules.
3. Keep the list of required checks short and intentional.

## Notes

- This file is documentation only. Enabling the protection requires repository admin rights in the GitHub UI or via the GitHub API with admin token.
- Separate bot accounts / GitHub App remain a recommended next step for real authentication of agent roles.
