# Playbook: existing projects (gated)

Existing code was written before these standards. Assume it may contain the same flaws as the breached border systems until an audit shows otherwise.

The onboarding flow has six phases and three gates. Phases 1 to 4 are read-only and happen on one draft pull request. Fixes start only after the developer approves the plan.

```
1 Understand  --GATE 1-->  2 Plan the audit  --GATE 2-->  3 Audit everything  ->  4 Propose fixes  --GATE 3-->  5 Fix  ->  6 Verify and close
  (brief)       developer     (audit plan)      developer     (report, finding      (plan)           developer     agent: AGENT, PAIR
                says proceed                    says proceed    files)                               merges the    team: DEVELOPER
                                                                                                     approved plan
```

## Read-only means read-only

- **Phases 1 to 4 do not change application code, configuration, dependencies, infrastructure or CI.** The only files you write are under `docs/security/`.
- Run Phases 1 to 3 in Claude Code **plan mode** or a Codex **read-only sandbox** where the tool allows it, and switch to a mode that can write only for Phase 4 and the gate files. Copilot: use Ask or Plan mode for Phases 1 to 3.
- Work on a branch named `security/onboard-<YYYY-MM-DD>` and open the pull request as a **draft**. CI fails an onboarding branch that changes anything outside `docs/security/`.
- Do not run the application against real data, do not contact anything outside localhost, and never print a secret value.

## The three gates

| Gate | After | What the developer does | What you do |
| --- | --- | --- | --- |
| **1 Understanding** | Phase 1 | Reads `PROJECT-BRIEF.md` and the drafted profile; corrects them, confirms the profile, and comments **proceed** on the draft PR (or says it in the session) | Push the brief and profile, then stop and wait |
| **2 Audit scope** | Phase 2 | Reads `AUDIT-PLAN-<date>.md`; changes order or scope; comments **proceed** | Push the audit plan, then stop and wait |
| **3 Fix plan** | Phase 4 | Marks a Decision on every plan row, sets `status: approved`, `approved_by`, `approved_on`, and **merges** the PR. The merged plan is the approval | Push the report, finding files and plan, then stop. Do not start fixes |

You never write Decision, approval, confirmation or risk-approver fields, at any gate. If the developer asks you to "just approve it", explain that approval has to be theirs and point to the fields.

When the developer runs the whole portfolio at once with `tools/audit-all.sh`, Gates 1 and 2 are folded into Gate 3: the developer reviews brief, plan and findings together in one PR.

---

## Phase 1. Understand the project

Goal: know what this system is, who uses it, and what would hurt most if it broke, before judging any code.

Read the README, build files, dependency manifests, entry points, routing, data models, configuration, Dockerfiles, infrastructure code, CI workflows and existing docs. Then write:

- `docs/security/PROJECT-BRIEF.md` from `.security/templates/PROJECT-BRIEF.md`: what the system does and for whom, architecture, users and roles, **tenants and how records belong to them**, **sensitive actions**, data and its class, **integrations and webhooks**, exposure, AI features, crown jewels (three to five things an attacker would most want), unknowns.
- `docs/security/PROJECT-PROFILE.md` from `.security/templates/PROJECT-PROFILE.md`, if missing: fill what you can see, mark every value `GUESS`, leave `confirmed_by` empty.

**Gate 1:** push both to the draft PR and stop: "The project brief and draft profile are ready for review. Please correct anything wrong, confirm the profile, and reply **proceed** when the audit can start."

## Phase 2. Plan the audit

Write `docs/security/AUDIT-PLAN-<YYYY-MM-DD>.md` from `.security/templates/AUDIT-PLAN.md`:

- Order: crown jewels and internet-facing parts first, then admin and staff functions, then everything else.
- Every area in the Phase 3 table, and which apply. Mark an area "not applicable" only with a reason.
- Which scanners are available and which are missing, and what the gap leaves unchecked.
- Risks specific to this stack (for example Supabase RLS, Firebase rules, an old ASMX service, a shared login realm, a mobile app).
- How a large repository is split, if needed. Coverage matters more than speed: the endpoint you skip is the one that gets breached.

**Gate 2:** push it and stop: "The audit plan is ready. Reply **proceed**, or tell me what to change."

## Phase 3. Audit every part

Follow `.security/playbooks/AUDIT.md` (inventory, scanners, manual review, rating) across **all** of these areas. Record each finding with file:line and rule ID.

| Area | What to check |
| --- | --- |
| Every endpoint | Auth, role check, owner and tenant scope, trusted client input, response fields, page caps, errors (list every route, including legacy, cron, queue consumers and server actions) |
| Authentication | Identity provider use, login logic, token verification, realms, sessions, MFA, rate limits, sign-up paths |
| Authorization | Policy layer, role assignment, row-level security, four-eyes on high-impact actions, UI-only checks |
| Tenant and owner scoping | Where the tenant comes from, whether every query is scoped, fetch-by-ID-alone, cross-tenant admin paths (R58, R59) |
| Mass assignment | Request bodies bound to models; whether role, status, price, owner or tenant can be set (R60) |
| Data handling | DTOs, secrets in responses, IDs, bulk export, logging of personal data |
| Secrets | Code, history, config, front-end env vars, mobile builds, Docker layers, CI files, agent and MCP config |
| Input and output | SQL/NoSQL, shell, HTML, Markdown and SVG sinks, SSRF and redirects, deserialization, `eval` |
| File upload and download | Checks by bytes, storage, public bucket URLs, authorization on download, signed URL lifetime (R35, R63) |
| Webhooks and payment callbacks | Signature, amount and reference checks, idempotency, replay, state transitions (R62) |
| OTP, reset and verification flows | Code storage, expiry, attempts, rate limits, codes in responses, account enumeration (R61) |
| Configuration | CORS, debug flags, security headers, cookie flags, error pages, framework security settings, per-environment config |
| Dependencies | Lockfile, pinning, known CVEs, unknown or typo-like packages, install scripts |
| CI/CD | Action pinning, permissions, `pull_request_target`, inline event data, secrets in workflows, who can deploy |
| Infrastructure as code and containers | Public buckets, open security groups, public databases, root containers, image secrets |
| Agent instruction files | Hidden Unicode, unexpected instructions in CLAUDE.md, AGENTS.md, Copilot files, rules files, MCP config |
| AI features | Permissions the assistant uses, retrieval filtering, output handling, approval for actions, logging |
| Mobile | Embedded keys, storage, TLS, exported components, client-side decisions |
| Logging and detection | Audit log coverage and where logs go |
| Backups and data lifecycle | Backup location and access, test or staging copies of real data, retention and deletion (ask the team) |
| Exposure (ask the team) | Which hostnames are public, whether admin apps are behind VPN or zero-trust, legacy services still deployed, certificate renewal |
| Incident readiness (ask the team) | Who is the incident contact for this app and client, how a breach is reported, whether a restore from backup has ever been tested |

Write:
- `docs/security/audits/AUDIT-<YYYY-MM-DD>.md` from `.security/templates/AUDIT-REPORT.md`, with the findings table in exactly the template's format.
- One `docs/security/findings/F-<NNN>.md` per Critical and High finding, from `.security/templates/FINDING.md`.

## Phase 4. Propose fixes

Write `docs/security/remediation/PLAN-<YYYY-MM-DD>.md` from `.security/templates/REMEDIATION-PLAN.md`. One row per finding:

- **ID** (same as the report), **severity**, **rule**, **root cause** (`RC-N`), **location**.
- **Proposed fix and test**: specific enough to judge in one to three sentences, with the test that proves it.
- **Owner**: `AGENT`, `PAIR` or `DEVELOPER` (table below). **Effort**: S, M or L. **Breaking?** and who is affected.
- **Order**: by class (see FIX.md), Criticals first; findings with the same root cause together.
- Leave **Decision, Risk approver, Expires, PR and Retest empty**, and `status: proposed`.

Also add every finding to `docs/security/AUDIT-STATUS.md` as `open`, set `current_plan`, and leave `baseline` for the developer to set when the PR merges. Then run `python3 -I .security/scripts/findings.py check .` and fix any format errors it reports.

### Who owns a fix

| Owner | Use when | Examples |
| --- | --- | --- |
| **AGENT** | The fix is inside the code, can be fully tested locally, needs no secrets or production access, and does not change behavior for legitimate users | Add missing owner or tenant scope, remove a hash from a DTO, parameterize a query, add a page cap, generic error handler, pin actions to SHA, add authorization matrix tests |
| **PAIR** | The agent can write the code, but a developer must decide something or verify outside the repo | Move to server-side sessions, separate admin token audience, four-eyes approval flow, ID migration, webhook signature with provider config |
| **DEVELOPER** | Needs access, judgment or coordination the agent must not have | Rotate a leaked secret, change identity provider config, move an admin app behind VPN, retire a deployed legacy service, change cloud or DNS settings, notify the client, anything in production |

When unsure, choose the stricter owner (DEVELOPER over PAIR over AGENT).

**Gate 3:** push the report, finding files, plan and register update, then stop and tell the developer, with live secrets and Critical findings at the very top:

> "The audit and remediation plan are ready for review: <paths>. Please mark each item approve, adjust, reject, accept-risk (with approver and expiry) or defer (with date), set the plan status to approved, and merge. I will not change code until then."

A live secret is rotated by a developer at once; rotation does not wait for the plan.

---

## Phase 5. Fix

Follow `.security/playbooks/FIX.md`: you fix approved `AGENT` items and draft `PAIR` items, one PR per root cause; developers handle `DEVELOPER` items.

## Phase 6. Verify and close

- Retest each fixed finding: run its tests and re-read the code. Record the evidence in the plan's Retest column and the register. An item is `fixed` only with evidence.
- Update `docs/security/AUDIT-STATUS.md`: statuses, `last_audit`, `next_audit_due`.
- Rejected items stay listed with the developer's reason. Accepted risks stay listed with approver and expiry; when they expire they are open again.

---

## Everyday changes (CHANGE route, after onboarding)

1. Read `AUDIT-STATUS.md` and the current plan. If your task touches a file with an open Critical or High finding, tell the developer first; the fix may need to come first.
2. For a sensitive feature, write the security contract first. For others, the three-line contract in the PR.
3. Run the **touch-zone check** on every endpoint you change:

| Question | Rule |
| --- | --- |
| Is authentication enforced on the server? | R4, R7 |
| Is the role checked on the server? | R13 |
| Is the query scoped by owner or tenant from the session? | R58, R59 |
| Can the client set role, status, price, owner or tenant? | R60 |
| Is any ID, role or claim trusted from the client? | R14 |
| Does the response include fields the caller should not see? | R19, R20 |
| Is there a page-size cap? | R22 |
| Are queries parameterized? | R31 |
| Are errors generic? | R23 |
| Does it have an AUTHZ-MATRIX row and tests? | R52 |

4. Do not copy an insecure pattern you find, even for consistency. Report new issues under "Existing issues found" and suggest adding them to the plan's New findings.
5. If `next_audit_due` has passed, recommend a re-run of Phases 1 to 4.
