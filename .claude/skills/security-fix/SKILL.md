---
name: security-fix
description: Fix approved security findings from the project's remediation plan, one PR per root cause, following the company FIX playbook. Use when the developer asks to fix security findings or work through the approved security plan.
---

Follow `.security/playbooks/FIX.md`.

1. Open the newest plan in `docs/security/remediation/`. If `status` is not `approved` with `approved_by` filled in by a developer, stop and tell the developer (route EXISTING: FIX BLOCKED).
2. Work on the item or root-cause IDs the developer names, or else the next items in Order whose Decision is `approve` or `adjust: ...` and whose Owner is AGENT or PAIR.
3. One branch and PR per root cause (`security/<RC-N>-<short-name>`): failing test first, AUTHZ-MATRIX row and tests (R52), the approved fix, run the tests, PR with the template in FIX.md, update the plan row's Status and PR.
4. An item is `fixed` only with retest evidence in the plan, the finding file and `AUDIT-STATUS.md`.
5. Never edit Decision, approval or risk fields. Never act on DEVELOPER items; you may draft a checklist for them.
6. New issues found while fixing go under "New findings" in the plan as `proposed`. Do not fix them.
