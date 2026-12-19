# Threat model: <project>

Written by: <agent and model>, run by <developer> on <YYYY-MM-DD>. Approved by: <developer, and security owner for GOV> on <date>.
Mark anything not confirmed as `GUESS`. Update it when a feature adds roles, actions, tenants or data.

## Users, roles and tenants

Tenant unit: <e.g. embassy, ministry, school, company, or "single tenant">. How a record belongs to a tenant and an owner: <column or relation>.

| Role | How the account is created | Actions | Records they may access | Tenant scope |
| --- | --- | --- | --- | --- |
| | | | | own / own tenant / all |

## Sensitive actions

| Action | Who may do it | Second approver? (R17) | Audit event (R39) |
| --- | --- | --- | --- |
| | | | |

## Data

| Data | Class | Where stored | Who can read it |
| --- | --- | --- | --- |
| | | | |

## Exposure and integrations

- Internet-facing parts:
- Private parts (VPN or zero-trust, R46, R55):
- Integrations, webhooks and payment callbacks (R62):

## Architecture

<Components, identity realms or audiences, where authorization and tenant scoping are enforced, where secrets live.>

## Five worst things an attacker could do

| # | Attack | Control that stops it | Test |
| --- | --- | --- | --- |
| 1 | | | |
