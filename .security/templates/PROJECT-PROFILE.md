# Project security profile

Copy to `docs/security/PROJECT-PROFILE.md`. Agents read this first on every task.
There are no defaults. An agent may draft values it can see in the code and must mark each one `GUESS`.
A developer confirms the profile by removing every `GUESS` and filling `confirmed_by` and `confirmed_on`.
**Until the profile is confirmed, agents treat the project as tier GOV.**

```yaml
project:                    # name
client:                     # client name, or "internal"
tier:                       # STANDARD or GOV. GOV = government client, or identity, travel, citizen, health or financial data at scale
status:                     # new | live | maintenance
security_owner:             # person who reviews security-sensitive PRs
confirmed_by:               # DEVELOPER fills in. Agents never write here.
confirmed_on:               # DEVELOPER fills in. Agents never write here.

stack:
  languages: []
  frameworks: []
  database:
  mobile:                   # none | React Native | Flutter | native iOS/Android
  hosting:                  # e.g. AWS, Azure, client data centre
  repo_host:                # e.g. GitHub

identity:
  provider:                 # e.g. Keycloak, Entra ID, Auth0, Cognito
  public_realm:             # realm or audience for public users, or "none"
  staff_realm:              # realm or audience for staff/admin
  mfa_staff:                # required | phishing-resistant (GOV admin)

tenancy:
  tenant_unit:              # e.g. embassy, ministry, school, company, or "single tenant"
  tenant_rule:              # how every query is scoped, e.g. "WHERE tenant_id = session.tenant_id via TenantScope middleware"
  owner_rule:               # e.g. "applicants see only rows where applicant_id = session.user_id"

sensitive_actions: []       # e.g. approve visa, refund, change fee, export, create admin. Each needs a security contract.

exposure:
  public_parts: []          # e.g. citizen portal, public API
  private_parts: []         # must sit behind VPN / zero-trust (R46)

data_classes: []            # public | internal | personal | identity documents | biometrics | payments | top tier

integrations:
  webhooks_and_payment_providers: []   # e.g. Paystack callback /api/pay/callback
  external_services_allowed: []        # R56
  approved_mcp_servers: []             # MCP servers agents may use on this project; empty = none

starter_template:           # repo URL of the company secure template, or "none yet"
approved_packages:          # link to the approved package list, or "registry proxy enforces"
ai_tools_allowed: []        # e.g. Claude Code, Codex, Copilot. GOV: confirmed in writing with the client
data_residency:             # country/region the data must stay in, or "none"

records_location:           # where full audit reports and finding files live: "repo" (docs/security/) or the private records repo URL (GOV option; see docs/VULNERABILITY-PROGRAM.md in the standards repo)

test_commands:
  unit:
  authz:                    # command that runs the authorization matrix tests
  lint:

exceptions: []              # approved exceptions to a rule: {rule: R37, what: "...", approved_by: , expires_on: }
```
