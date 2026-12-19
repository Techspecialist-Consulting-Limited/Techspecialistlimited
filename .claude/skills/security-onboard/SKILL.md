---
name: security-onboard
description: Understand this project, audit every part of its code and configuration read-only, and write findings and a remediation plan for developer approval, stopping at three gates. Use for a security audit, vulnerability check, security review, or onboarding an existing project to the company security standards.
---

Follow `.security/START-HERE.md`, then `.security/playbooks/EXISTING-PROJECT.md` Phases 1 to 4, on a branch `security/onboard-<YYYY-MM-DD>` with a draft PR. Work in plan mode for Phases 1 to 3.

1. **Understand**: `docs/security/PROJECT-BRIEF.md` and a drafted `PROJECT-PROFILE.md` (values marked `GUESS`). **Gate 1**: push, stop, wait for "proceed".
2. **Plan the audit**: `docs/security/AUDIT-PLAN-<YYYY-MM-DD>.md`. **Gate 2**: push, stop, wait for "proceed".
3. **Audit every area** in the Phase 3 table using `.security/playbooks/AUDIT.md`. Run only scanners already installed; list missing ones. Report to `docs/security/audits/AUDIT-<YYYY-MM-DD>.md` with the findings table in the template's exact format, plus `docs/security/findings/F-<NNN>.md` for each Critical and High.
4. **Propose fixes**: `docs/security/remediation/PLAN-<YYYY-MM-DD>.md`, each item with root cause and owner (AGENT, PAIR, DEVELOPER). Add findings to `AUDIT-STATUS.md`. Run `python3 -I .security/scripts/findings.py check .` and fix format errors. **Gate 3**: push, stop.

Rules for this skill:
- Write only under `docs/security/`. Nothing else changes.
- Leave every Decision, approval, confirmation and risk field empty; `status: proposed`.
- Never paste secret values or real personal data; give location and "rotate". No exploit steps. Stop if you see exposed real data (R67).
- End by putting live secrets and Critical findings first, then asking the developer to review, decide each item, set `status: approved`, and merge the plan.
