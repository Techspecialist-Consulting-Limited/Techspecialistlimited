# Project brief: <project>

Written by: <agent and model>, run by <developer> on <YYYY-MM-DD>. Standards version: <.security/VERSION>.
Mark anything not confirmed by the team as `GUESS`. This brief is Gate 1: a developer reads it and says "proceed" or corrects it before the audit starts.

## What it is

<Two or three sentences: what the system does, for which client, tier STANDARD or GOV.>

## Architecture

| Component | Type (web app, API, worker, DB, storage, third party) | Tech | Internet-facing? | Notes |
| --- | --- | --- | --- | --- |
| | | | | |

How they connect: <short description>

## Users and roles

| Role | How the account is created | What they may do | What records they may see |
| --- | --- | --- | --- |
| | | | |

## Tenants and ownership

- Tenant unit: <e.g. embassy, ministry, school, or "single tenant">
- How a record is tied to a tenant and an owner: <column or relation, e.g. `applications.embassy_id`>
- Where scoping is enforced today: <middleware, repository layer, RLS, per handler, or "not found">

## Sensitive actions

| Action | Who may do it | Where in code | Second approver? |
| --- | --- | --- | --- |
| <e.g. approve visa, refund, change fee, export, create admin> | | | |

## Data

| Data | Class | Where stored | Who can read it |
| --- | --- | --- | --- |
| | | | |

## Integrations

| Service | Direction | How it authenticates | Webhook or callback endpoint |
| --- | --- | --- | --- |
| <e.g. payment provider> | inbound callback | signature header | `/api/payments/callback` |

## Exposure

- Public parts:
- Parts that should be private:
- Hostnames known from code or config:

## AI features

<None, or what they do and what data they reach.>

## Crown jewels

1. <What an attacker would most want, e.g. "approve or deny any visa">
2.
3.

## Unknowns and questions for the team

-
