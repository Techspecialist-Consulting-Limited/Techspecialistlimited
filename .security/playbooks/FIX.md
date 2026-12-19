# Playbook: fixing approved security findings

Use only when the newest `docs/security/remediation/PLAN-<date>.md` on the default branch has `status: approved` and `approved_by` filled in by a developer. If not, the route is **EXISTING: FIX BLOCKED** (see START-HERE): stop and say so.

## What you may fix

| Owner in plan | Decision | What you do |
| --- | --- | --- |
| AGENT | approve | Fix it |
| AGENT | adjust: note | Fix it the way the note says |
| PAIR | approve or adjust | Write the code and tests; list what the developer must decide or verify before merge |
| DEVELOPER | any | Do not do it. You may draft a step-by-step checklist for the developer in the PR or an issue |
| any | reject, accept-risk, defer, or empty | Do not touch it |

## Fix order

Follow the plan's Order column. When the developer has not set an order, use this one:

1. Authentication bypass and cross-user or cross-tenant access (R4 to R14, R58 to R60)
2. Exposed secrets (code side; rotation is a DEVELOPER item and happens first)
3. Unauthenticated admin or internal APIs
4. Injection and file upload or download
5. Critical and High dependency vulnerabilities
6. Configuration (CORS, headers, debug, errors)
7. Hardening

## How to fix

1. **One pull request per root cause.** All approved items with the same `RC-N` go in one PR, because fixing the shared cause (for example adding the scoping layer) fixes them together. Branch: `security/<RC-N>-<short-name>` (or `security/<F-NNN>-<short-name>` for a single finding). PR title starts with the finding IDs.
2. **Test first.** Write a test that fails because of the finding (for example "user B's token on GET /applications/{A's id} returns 404"). Add or update the endpoint's row in `docs/security/AUTHZ-MATRIX.md`. Describe behavior; never write exploit code against real systems.
3. **Fix** as approved, following `.security/SECURITY-RULES.md`. Use the project's shared auth, policy and scoping layer; if none exists and the plan says to add one, add it once and use it everywhere the root cause appears.
4. **Run** the new tests, the matrix tests (`test_commands.authz` in the profile) and the existing suite for the affected area. Report results honestly.
5. **Breaking changes**: if the plan marked one, say at the top of the PR who it affects and what they must change.
6. **Update the plan row**: Status `in review` and the PR link. You may write a row's Status, PR and Retest cells. You never write the plan's top `status`, `approved_by`, `approved_on`, or any row's Decision, Risk approver or Expires.
7. **Stay in scope.** A new issue found while fixing goes under "New findings" in the plan as `proposed`. Do not fix it.

## Closing an item (retest)

An item becomes `fixed` only when the Retest column has evidence: the test names and their passing run, or what was re-read and confirmed. Put the same evidence in the finding file's Retest section and in `AUDIT-STATUS.md`. You may draft the evidence; the reviewer confirms it by merging. Then run `python3 -I .security/scripts/findings.py check .`.

## PR description

```
Fixes: <finding IDs> (root cause <RC-N>) from docs/security/remediation/PLAN-<date>.md
Severity: <...>   Rules: <R-IDs>   Owner: AGENT | PAIR
What was wrong: <one sentence, no exploit steps>
What changed: <files and approach>
Tests: <tests added; AUTHZ-MATRIX rows; results of the run>
Retest evidence: <what proves each finding is fixed>
Breaking change: <none, or who is affected>
Developer to decide or verify (PAIR only): <list>
Not done or not verified: <honest list>
```

## Developer items

For `DEVELOPER` items, you may draft an issue or checklist describing what to do and how to verify it. Leave the action itself (rotating keys, changing cloud, DNS, identity provider or production settings, contacting the client) to the developer.
