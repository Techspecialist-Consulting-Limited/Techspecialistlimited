# Route NEW: starting a project secure by default

Use this route when the repository has no application code yet. Do the steps in order. Do not write feature code until steps 1 to 4 are done.

## 1. Profile, threat model and architecture approval (before any code)

1. Create `docs/security/AUDIT-STATUS.md` from its template with `project_stage: new` and `baseline: none`, so later sessions keep this project on the NEW route until its first audit is approved.
1. Create `docs/security/PROJECT-PROFILE.md` from `.security/templates/PROJECT-PROFILE.md`. Ask the developer for what you cannot know: client, tier, hosting, data classes, identity provider, tenant unit, sensitive actions, integrations. The developer confirms it (`confirmed_by`). Until then, work as tier GOV.
2. Write `docs/security/THREAT-MODEL.md` from `.security/templates/THREAT-MODEL.md`, one or two pages:
   - Who uses the system (public users, staff, admins, partners, other systems) and the tenant unit.
   - What each role may do and see, as a table: role, actions, records they may access, tenant scope.
   - Sensitive actions (approvals, payments, exports, role changes) and who may do each.
   - What data is held and its class (public, internal, personal, top tier).
   - Which parts face the internet and which must be private (R46, R55).
   - Integrations, webhooks and payment callbacks.
   - The five worst things an attacker could do, and which control stops each.
3. Write a short architecture note in the threat model: components, identity realms, where authorization and tenant scoping are enforced, where secrets live.
4. **Stop for architecture approval.** The developer (and for GOV, the security owner) reviews the threat model and architecture and replies "approved". Do not continue without it.

## 2. Start from the approved template

- If the company starter template exists (`starter_template` in the profile), start from it. Do not rebuild authentication, authorization, logging or error handling yourself.
- Otherwise build these foundations first, as separate modules, with tests:
  1. **Auth middleware** applied globally, deny by default (R4), verifying the identity provider's tokens fully (R7).
  2. **Policy layer**: one function or module that answers "may user U do action A on record X in tenant T?" (R13).
  3. **Scoping layer**: every repository or query helper takes the session's owner and tenant and filters by them (R58, R59). No fetch-by-ID helper without it.
  4. **Input schemas** per action with allowlisted fields (R60), and **response schemas** per entity (R19).
  5. **Public endpoint list** `docs/security/PUBLIC-ENDPOINTS.md` and a test that fails if a route without auth is not on the list.
  6. **Error handler** returning generic errors in production (R23).
  7. **Audit logger** (R39): who, what, record, old and new value, when, from where.
  8. **Config loader** that reads secrets only from environment or the secrets manager (R26) and refuses to start if one is missing.
  9. **Pagination helper** with a hard maximum (R22).
  10. **Test-accounts factory**: creates synthetic users for every role and at least two tenants, so authorization matrix tests can run (R52). Never real data (R67).
- Separate the public app and the staff/admin app: separate identity realms or audiences (R8) and, for GOV, separate deployments (R55).

## 3. First vertical slice proves the pattern

Build one complete feature end to end (for example "applicant views their own application") through every foundation: auth, policy, scoping, schemas, audit log, pagination. Write its security contract (`.security/templates/SECURITY-CONTRACT.md`), its rows in `docs/security/AUTHZ-MATRIX.md`, and the full matrix tests, including another user's record and another tenant's record. The developer reviews this slice as the pattern every later feature copies.

## 4. Repository security setup

Confirm these exist (`tools/install.sh` in the central repo adds them):

- [ ] `CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/security.instructions.md`
- [ ] `.security/` (central standards, installed and updated by the sync)
- [ ] `docs/security/` with profile, threat model, AUDIT-STATUS, PUBLIC-ENDPOINTS, AUTHZ-MATRIX
- [ ] `.github/workflows/security.yml` calling the central checks
- [ ] `.github/CODEOWNERS` with the security reviewer on protected paths (R44)
- [ ] `.gitignore` covering `.env`, `*.pem`, `*.key`, credential files
- [ ] `.env.example` with placeholder names only (create it if missing; `install.sh` warns when it is absent)
- [ ] `.npmrc` with `ignore-scripts=true` next to every `package.json` (Node projects)
- [ ] `SECURITY.md` with the disclosure contact
- [ ] Lockfile committed

Tell the developer that branch protection, secret push protection and the organization ruleset must be on in GitHub; you cannot do that from code.

## 5. Dependencies

New dependency: stop and ask (R40). For each package the developer agrees to, write one line in the PR: name, version, why, how you verified it. Pin exact versions (R41).

## 6. Build features

For each feature:

1. Update the role table in `THREAT-MODEL.md` if the feature adds roles, actions, tenants or data.
2. Security contract: full template for sensitive features, three lines in the PR for others.
3. Build it with the foundations from step 2, copying the vertical slice.
4. Add its AUTHZ-MATRIX rows and tests (R52).
5. Run `.security/CHECKLIST.md`.

## 7. Before first deployment

- [ ] A full audit (Phases 1 to 4 of `EXISTING-PROJECT.md`) has run on the finished code and its plan is approved; `docs/security/AUDIT-STATUS.md` has `baseline` set.
- [ ] Staff and admin apps are reachable only through VPN or a zero-trust gateway (developer confirms; R46).
- [ ] No production credentials anywhere in the repo or CI except through OIDC or the secrets manager.
- [ ] A penetration test (A3) is booked: required for GOV before go-live.
- [ ] The app is in the central `tools/app-register.csv`.
