---
agent: agent
description: Fix the next approved security items from the remediation plan, one PR per root cause
---

Follow `.security/playbooks/FIX.md`.

1. Open the newest plan in `docs/security/remediation/`. If its status is not `approved` with `approved_by` filled in, stop and say so (route EXISTING: FIX BLOCKED).
2. Take the items the developer names (${input:items:Item or root-cause IDs, or leave empty for the next one}), or else the next items in Order whose Decision is `approve` or `adjust` and whose Owner is AGENT or PAIR.
3. One branch and PR per root cause: failing test first, AUTHZ-MATRIX row, fix, run tests, PR with the template in FIX.md, update the plan row's Status and PR. Record retest evidence before any item is marked fixed.

Never change Decision, approval or risk fields. Do not act on DEVELOPER items; you may draft a checklist for them.
