# Remediation plan: <project> (<YYYY-MM-DD>)

```yaml
audit_report: docs/security/audits/AUDIT-<YYYY-MM-DD>.md
standards_version: <.security/VERSION>
proposed_by: <agent and model>, run by <developer name>
status: proposed          # proposed | approved | in progress | done   (developer sets approved)
approved_by:              # DEVELOPER fills in. Agents never write here.
approved_on:              # DEVELOPER fills in. Agents never write here.
```

## Act today (outside the plan)

<Live secrets to rotate and Critical findings that need containment now. These do not wait for approval. Empty if none.>

## How to review this plan (developer)

1. Read the audit report's Top line and every Critical and High finding file.
2. In each row, write a **Decision**:
   - `approve`: do the proposed fix.
   - `adjust: <note>`: do it, changed as the note says. You may also change Owner or Order.
   - `reject: <reason>`: the finding is wrong or not worth fixing. Say why.
   - `accept-risk`: real, but not fixing now. Fill **Risk approver** and **Expires** (at most 6 months, 3 for GOV).
   - `defer`: fix later. Fill **Expires** with the date it comes back.
3. Set `status: approved`, `approved_by` and `approved_on` above, and merge this plan through a PR. **The merged plan is the approval.** Agents start fixes only after that.

## Items

Fix order by class: (1) auth bypass and cross-user or cross-tenant access, (2) exposed secrets, (3) unauthenticated admin or internal APIs, (4) injection and file upload, (5) critical dependencies, (6) configuration, (7) hardening.
One PR per root cause (RC): items sharing an RC are fixed together.

Owner: AGENT (agent fixes), PAIR (agent drafts, developer decides or verifies), DEVELOPER (developer handles).
Status: proposed, in progress, in review, fixed, accepted risk, deferred, rejected. An item is `fixed` only when **Retest** has evidence.

| Order | ID | Severity | Rule | Root cause | Location | Proposed fix and test | Owner | Effort | Breaking? | Decision | Risk approver | Expires | Status | PR | Retest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | F-001 | Critical | R13, R59 | RC-1 | `src/api/applications.ts:42` | Scope query by owner and tenant via the policy layer; test: user B gets 404 on user A's application | AGENT | S | no | | | | proposed | | |

## Developer notes

<The reviewer's comments on the plan as a whole.>

## New findings (found during fixing)

New issues found while fixing go here as `proposed`. They are not fixed until a developer decides.

| ID | Severity | Rule | Root cause | Location | Proposed fix | Owner | Decision | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
