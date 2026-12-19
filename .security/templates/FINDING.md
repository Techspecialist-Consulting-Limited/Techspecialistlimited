# F-<NNN>: <short title, e.g. "Any logged-in applicant can read other applicants' passports">

Required for every Critical and High finding. Save as `docs/security/findings/F-<NNN>.md`.
Medium and Low findings need only their row in the audit report and the plan.
Never paste a secret value, a real person's data or working exploit steps. Give locations and types only.

```yaml
id: F-<NNN>                 # same ID in the audit report, the plan and AUDIT-STATUS.md
title: <same as heading>
severity: <Critical | High>
confidence: <confirmed | likely | needs manual test>
category: <see the category list in .security/playbooks/AUDIT.md>
rules: [<R-IDs, e.g. R13, R58>]
root_cause: RC-<N>          # findings with the same cause share one RC and one fix PR
found_in_audit: docs/security/audits/AUDIT-<YYYY-MM-DD>.md
commit: <git SHA audited>
proposed_owner: <AGENT | PAIR | DEVELOPER>
status: open                # open | in progress | fixed | accepted risk | deferred
```

## What is wrong

<Two or three plain sentences a developer who has never seen this code can follow.>

## Evidence

| Location | What it shows |
| --- | --- |
| `<path>:<line>` | <e.g. "handler loads application by id with no owner or tenant filter"> |
| `<route>` | <method and path affected> |

Scanner reference, if any: <tool, rule ID, report file>. Confirmed by reading the code: <yes | no, and why not>.

## Who can exploit it and what they get

- **Attacker needs:** <nothing | any account | a specific role | network position>
- **They can:** <read / change / delete / approve ... what, for how many records or users>
- **Impact:** <data (class and rough volume), money, admin control, availability, client trust, legal>
- **Affected routes or records:** <list>

## Root cause

<The pattern that caused it, not just this line. Example: "No shared policy layer; each handler loads records by ID and checks only that a session exists." List other places with the same pattern, or "searched, none found".>

## Recommended fix

<Specific enough to judge in review. Name the shared function, middleware or schema to use.>

**Alternative and trade-off:** <if any>

**Test that proves the fix:** <e.g. "user B's token on GET /applications/{A's id} returns 404; add the row to the authorization matrix">

**Breaking change:** <none | who is affected and what they must change>

**Effort:** <S | M | L>    **Regression risk:** <low | medium | high, and why>

## Act today?

<"No", or what must happen before the plan is approved, e.g. "rotate the key at config/prod.json:12 now; the code fix can wait for the plan".>

## Decision (developer only, agents never write here)

```yaml
decision:          # approve | adjust: <note> | reject: <reason> | accept-risk | defer
decided_by:
decided_on:
risk_approver:     # required for accept-risk
expires_on:        # required for accept-risk (at most 6 months; 3 for GOV)
defer_until:       # required for defer
```

## Retest

```yaml
fixed_in_pr:
retested_by:
retested_on:
evidence:          # test name and run result, or what was checked; required before status: fixed
```
