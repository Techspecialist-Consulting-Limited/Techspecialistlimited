# Security audit procedure (Phase 3)

**This is the procedure for Phase 3 of `.security/playbooks/EXISTING-PROJECT.md`. It is never a route of its own.** An audit request goes through Phases 1 to 4 of that playbook: understand, plan, audit (this file), propose fixes. Run it as a baseline on every existing app, before go-live on new apps, every 90 days for GOV and 180 days for STANDARD, and after major changes.

**Mode: read-only.** You do not change application code, run the app against real data, or contact any server outside localhost. You read code, run local scanners if available, and write the report and finding files under `docs/security/`. Fixes happen only after a developer approves the remediation plan (Gate 3).

Output:
- `docs/security/audits/AUDIT-<YYYY-MM-DD>.md` from `.security/templates/AUDIT-REPORT.md`
- `docs/security/findings/F-<NNN>.md` for every Critical and High, from `.security/templates/FINDING.md`
- rows added to `docs/security/AUDIT-STATUS.md`

If the session cannot write files, print them, each starting with a line `===== AUDIT` or `===== FINDING F-<NNN>`.

## Step 1. Inventory (map the attack surface)

1. Identify the stack: languages, frameworks, database, identity provider, hosting hints (Dockerfile, IaC, CI files).
2. **List every endpoint.** Routes, controllers, API handlers, GraphQL resolvers, server actions, serverless functions, websocket handlers, webhooks and callbacks, cron jobs and queue consumers, file download routes, legacy services (`.asmx`, `.svc`, `/v1/`, `/old/`). For each: method, path, handler file:line, auth applied, role checked, owner or tenant scope applied, listed as public, has an AUTHZ-MATRIX row.
3. **Read the front-end bundle sources** for API URLs, hostnames and keys. Every URL the front end can call is public knowledge (R24). Flag any endpoint the front end calls that is not in the server route list.
4. List user types, how each signs up or is created, and the tenant unit (embassy, ministry, school, company).
5. List data classes held (personal, identity documents, biometrics, payments, top tier).
6. List external integrations, webhooks, payment providers and AI features.

Write the inventory into the report before moving on. Coverage matters more than speed: an unlisted endpoint is the one that gets breached.

## Step 2. Automated scans (run what is installed; note what is not)

Run each tool that is available, from the repository root. Do not install tools without the developer's approval. Record each tool's version, exact command and count. Write raw output outside the repository (for example `/tmp`) or under the git-ignored `.security-scan/`; never commit raw scanner output, since it can contain secret values.

| Check | Command (if installed) |
| --- | --- |
| Secrets in code and history | `gitleaks git --redact --report-path /tmp/gitleaks.json .` (older gitleaks: `gitleaks detect --source . --redact`) |
| Static analysis (company rules) | `semgrep scan --metrics=off --config .security/semgrep/ --json -o /tmp/semgrep.json .` |
| Static analysis (registry, optional) | `semgrep scan --metrics=off --config p/owasp-top-ten .` only if the network allows `semgrep.dev`; note it if not |
| Known-vulnerable dependencies | `osv-scanner scan source -r .` (or `npm audit`, `pip-audit`, `dotnet list package --vulnerable`) |
| Containers, IaC, secrets, misconfig | `trivy fs --scanners vuln,secret,misconfig .` |
| IaC (Terraform, Kubernetes, CloudFormation) | `checkov -d .` |
| GitHub workflows | `zizmor .github/workflows` |
| Hidden Unicode | `python3 -I .security/scripts/check_unicode.py .` |

Scanner output is a starting point. Confirm each finding by reading the code before reporting it. Mark what you could not confirm as `likely` or `needs manual test`.

## Step 3. Manual review (what scanners miss)

Go through each item. For each failure record file:line, rule ID and a one-line description. These are ordered by how often they caused the real breaches in our research.

### 3.1 Authentication (R4 to R12)
- [ ] Every endpoint from Phase 1 requires auth, except those in `PUBLIC-ENDPOINTS.md`.
- [ ] Login success is decided by the server; the front end cannot fake it.
- [ ] Tokens are fully verified (signature, issuer, audience, expiry); `alg: none` rejected.
- [ ] Admin APIs reject tokens from the public app (separate realm or audience).
- [ ] Sessions are not built from data the client can edit.
- [ ] No open self-registration on staff, admin or partner-to-admin paths.
- [ ] Rate limiting on login, OTP, reset, sign-up.

### 3.2 Authorization (R13 to R18)
- [ ] Every handler checks role on the server.
- [ ] Every handler that takes a record ID checks the caller may access that record.
- [ ] No handler trusts a user ID, role, tenant or claim from headers, body, query or unsigned cookies. Search for patterns like `req.body.userId`, `req.headers['x-role']`, `isAdmin` from input, `claims` read from a header.
- [ ] Sign-up cannot set its own role; role changes are admin-only and logged.
- [ ] Database RLS or rules are on and deny by default where the client can reach the DB; no `allow read, write: if true`.
- [ ] High-impact actions (fees, service switches, bulk approvals, role changes, deletes) need a second approver.
- [ ] No access rule exists only in the UI.

### 3.2a Tenant and owner scoping, mass assignment (R58 to R60)
- [ ] Where does the tenant come from? Only the verified session or a server lookup.
- [ ] Every query for user or tenant data is scoped in the query (or by RLS). Search for `findById`, `findOne({ id`, `get(id)`, `.find(id)`, `WHERE id =` with no owner or tenant filter.
- [ ] A wrong-tenant ID returns 404, not the record. Admin "all tenants" paths are separate and restricted.
- [ ] Request bodies are not bound straight to models (`Object.assign(model, req.body)`, `Model.update(req.body)`, `**request.data`, `[Bind]` of whole entities). Role, status, price, owner, tenant and approval fields cannot be set by the client.

### 3.3 Data exposure (R19 to R25)
- [ ] Responses use explicit schemas; no raw model serialization.
- [ ] No OTPs, CAPTCHA answers, verification codes, password hashes, reset tokens or keys in any response. Search response objects and serializers for `password`, `hash`, `otp`, `code`, `captcha`, `token`, `secret`.
- [ ] IDs exposed in URLs are non-guessable.
- [ ] Every list and search endpoint has a maximum page size; no unbounded export.
- [ ] Production errors are generic.

### 3.4 Secrets and passwords (R26 to R30)
- [ ] No secrets in code, config, Dockerfiles, CI files or git history (Phase 2 confirms).
- [ ] No server secrets in front-end env vars or mobile builds.
- [ ] Passwords hashed with Argon2id or bcrypt; flag MD5, SHA-1, plain SHA-256 or plaintext.

### 3.5 Injection and common flaws (R31 to R38)
- [ ] SQL/NoSQL built with string concatenation or interpolation.
- [ ] Shell calls with user input.
- [ ] Unsafe HTML sinks without sanitization; CSP present.
- [ ] Server-side fetch of user-supplied URLs without allowlist (SSRF).
- [ ] Upload handling (type, size, storage location).
- [ ] Unsafe deserialization or `eval`.
- [ ] CORS, debug flags, security headers, bucket permissions in config and IaC.
- [ ] Secrets or personal data written to logs.

### 3.5a Sensitive flows (R61 to R65)
- [ ] OTP, reset and verification codes: random, hashed, single use, short expiry, attempt limits, rate limits, never in responses or logs; responses do not reveal whether an account exists.
- [ ] Webhooks and payment callbacks: signature verified on the raw body, amount and reference checked against the server record, idempotent, replay-safe, valid state transitions only, listed in `PUBLIC-ENDPOINTS.md`.
- [ ] Uploads checked by bytes; downloads recheck authorization; stored files served by short-lived signed URLs, never public bucket URLs.
- [ ] Server-side URL fetches recheck the allowlist on redirects and resolved IPs.
- [ ] User or AI supplied Markdown, SVG, HTML and file names are sanitized or served as attachments.

### 3.6 Logging and detection (R39)
- [ ] Logins, failures, role changes, sensitive views, exports and admin actions are logged with who, what, when, where.

### 3.7 Dependencies and pipeline (R40 to R44)
- [ ] Lockfile present; versions pinned.
- [ ] Packages that look unknown, very new or typo-like are flagged.
- [ ] Install scripts disabled for Node.
- [ ] Workflows: actions pinned to SHA, minimal permissions, no `pull_request_target` with PR checkout, no inline `${{ github.event.* }}` in `run:`.
- [ ] Agent instruction files contain no hidden Unicode or unexpected instructions.

### 3.8 Exposure, backups and operations (R45 to R47; ask the developer where code cannot tell you)
- [ ] Where are backups, who can read them, are they encrypted? Is real data copied into test or staging?
- [ ] Which hostnames serve this app? Are admin/staff parts reachable from the public internet?
- [ ] Legacy endpoints or services still deployed?
- [ ] TLS certificate auto-renewal in place?

### 3.9 AI features (R48 to R50), mobile (R51), GOV rules (R54 to R57) if applicable

### 3.10 Stop rule
If you find what looks like real exposed personal or citizen data, stop, do not open or download more, and tell the developer at once (R67).

## Step 4. Rate and write the findings

### Severity

By what an unauthenticated or low-privilege attacker could do:

| Severity | Meaning | Examples from our research | Target (see docs/VULNERABILITY-PROGRAM.md) |
| --- | --- | --- | --- |
| Critical | Read or change many users' data, cross tenants, or take admin control, with no or low-privilege access | Open APIs (Ghana, Zambia), client-trusted role (Ethiopia), user ID 0 (Fiji), any-password login (BMIS) | Contain same day, fix within 7 days |
| High | Same, but needs a specific account or condition; or a live secret exposed | Secrets in responses, MD5 passwords, missing owner check on one entity, unsigned payment callback | 30 days |
| Medium | Weakens defenses or leaks limited data | Verbose errors, no rate limit, missing headers, unbounded list behind auth | 90 days |
| Low | Hardening and hygiene | Missing audit log fields, unpinned dev dependency | Next cycle |

### Confidence

- `confirmed`: you read the code path end to end and the flaw is there.
- `likely`: the code strongly suggests it, but part of the path (config, middleware, deployment) is not visible.
- `needs manual test`: only a test against a running system can tell. Say what the test would be.

### Category (use one)

`authn`, `authz-object` (another user's record), `authz-function` (another role's action), `tenant`, `mass-assignment`, `data-exposure`, `secret`, `injection`, `xss`, `ssrf`, `file`, `webhook-payment`, `otp-reset`, `config`, `crypto`, `dependency`, `ci-cd`, `iac-container`, `agent-config`, `ai-feature`, `mobile`, `logging`, `business-logic`, `exposure`.

### Root cause

Group findings that share one cause (for example "no shared policy layer") under the same `RC-N`, so they are fixed in one PR. Look for every other place with the same pattern before you write the finding.

### Writing each finding

- One row per finding in the report's findings table, in exactly the template's columns. IDs are `F-001`, `F-002` ... and are never reused in the project; on a re-audit continue from the highest existing ID and reuse the old ID if the same flaw is still there.
- A detail file for every Critical and High (`.security/templates/FINDING.md`).
- **Never** paste a secret value, a real person's data or working exploit steps. Give the location and type only, and write "rotate" for live secrets.
- Fill the Top line counts so they match the table, and the Coverage table honestly.

Update `AUDIT-STATUS.md` (add every finding as `open`), then continue with Phase 4 of `.security/playbooks/EXISTING-PROJECT.md`.

If you find a live secret or a Critical issue, say so at the very top of your reply, so the developer can act before reading the rest.

## Step 5. Check the output

Run `python3 -I .security/scripts/findings.py check .` once the plan is written. It checks the findings table format, that every Critical and High has a detail file, that counts match, and that the plan covers every finding. Fix what it reports.

## Step 6. Optional: testing on staging (separate from the audit)

Some findings are `needs manual test`. Testing them against a running system is **not** part of the read-only audit and happens only when all of these are true:

- A named person has given written permission for that environment and that time window.
- It is a staging or test environment with **synthetic data only**, never production.
- Test accounts exist for each role and tenant (from the project's test-accounts factory).
- Requests are rate limited and limited to the findings being checked. No scanning of other hosts.
- You stop at once if you see real personal or citizen data (R67).

Record what was tested, by whom, and the result in the finding's Retest section.
