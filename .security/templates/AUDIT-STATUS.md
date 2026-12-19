# Audit status

Copy to `docs/security/AUDIT-STATUS.md`. This is the project's findings register: one row per finding, kept current.
Agents read it to choose their route and to see open findings in the code they touch.

```yaml
project_stage: existing   # new (built under these standards from the start) | existing. Set by the developer.
baseline: none            # date the first full audit's plan was APPROVED (merged), or none. Set by the developer at Gate 3, never by an agent.
last_audit: none          # date of the most recent full audit (A2)
last_pentest: none        # date of the last independent penetration test (A3)
next_audit_due: none      # last_audit + 90 days (GOV) or + 180 days (STANDARD)
current_plan: none        # docs/security/remediation/PLAN-<date>.md
```

## Findings

| ID | Severity | Rule | Location | Title | Owner | Status | Fixed in / decision | Retest evidence | Expires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

Status values: open, in progress, fixed (needs retest evidence), accepted risk (needs approver and expiry), deferred (needs date), rejected (needs reason).
Expired accepted risks and passed defer dates count as open again.
