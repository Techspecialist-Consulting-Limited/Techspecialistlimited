---
agent: agent
description: Understand this project, audit everything read-only, and propose a fix plan, stopping at each developer gate
---

Follow `.security/START-HERE.md`, then `.security/playbooks/EXISTING-PROJECT.md` Phases 1 to 4 on a branch `security/onboard-<today>` with a draft PR:

1. Understand the project: write `docs/security/PROJECT-BRIEF.md` and draft `PROJECT-PROFILE.md` (every value `GUESS`). **Gate 1: stop and wait for "proceed".**
2. Plan the audit: `docs/security/AUDIT-PLAN-<today>.md`. **Gate 2: stop and wait for "proceed".**
3. Audit every area in the Phase 3 table using `.security/playbooks/AUDIT.md`. Write the report to `docs/security/audits/`, and one file per Critical and High in `docs/security/findings/`.
4. Write the plan to `docs/security/remediation/PLAN-<today>.md`, update `AUDIT-STATUS.md`, and run `python3 -I .security/scripts/findings.py check .`. **Gate 3: stop.**

Do not change anything outside `docs/security/`. Leave all Decision, approval and confirmation fields empty. Put live secrets and Critical findings at the top of your reply.
