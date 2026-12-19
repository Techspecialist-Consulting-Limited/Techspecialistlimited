# Security audit: <project> (<YYYY-MM-DD>)

```yaml
project: <name>
client: <client or internal>
tier: <STANDARD | GOV>
commit: <git SHA audited>
standards_version: <contents of .security/VERSION>
auditor: <agent and model>, run by <developer name>
assurance: A2                   # A1 automated only | A2 agent audit | A3 human pentest
scope: <whole repository | listed parts>
brief: docs/security/PROJECT-BRIEF.md
plan: docs/security/remediation/PLAN-<YYYY-MM-DD>.md
```

## Top line

<Two or three sentences for someone who reads nothing else: the worst problem in plain words, whether anything needs action today, and the counts below. Live secrets and Critical findings first. Never "the app is secure".>

| Critical | High | Medium | Low | Total | Needs manual test |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | 0 |

**Act today:** <none, or one line per item: "F-003 rotate the payment API key (location only)".>

## Findings

One row per finding, worst first. Keep this table's columns and format exactly: scripts and the cross-app summary read it.
ID format `F-NNN` (three digits, never reused in this project). Root cause `RC-N` groups findings with one shared fix.

| ID | Severity | Confidence | Category | Rule | Location | Title | Root cause | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F-001 | Critical | confirmed | authz-object | R13, R59 | `src/api/applications.ts:42` | Any logged-in user can read any application by ID | RC-1 | AGENT | open |

Critical and High findings each have a detail file: `docs/security/findings/F-<NNN>.md` (from `.security/templates/FINDING.md`).

## Root causes

| Root cause | Findings | One-line description | Fix as one PR? |
| --- | --- | --- | --- |
| RC-1 | F-001, F-004 | No shared policy layer; handlers load records by ID alone | yes |

## Audit approach

<From Phase 2 of the playbook: order (crown jewels and internet-facing parts first), areas covered, areas marked not applicable with the reason, how a large repository was split, stack-specific risks.>

## Coverage

| Area (Phase 3 table) | Covered? | Notes |
| --- | --- | --- |
| Every endpoint | yes / partly / no / n/a | <e.g. "62 of 62 routes listed"> |
| Authentication | | |
| Authorization | | |
| Tenant and owner scoping | | |
| Data handling | | |
| Secrets | | |
| Input and output | | |
| File upload and download | | |
| Webhooks and payment callbacks | | |
| OTP, reset and verification flows | | |
| Configuration | | |
| Dependencies | | |
| CI/CD | | |
| Infrastructure as code and containers | | |
| Agent instruction files | | |
| AI features | | |
| Mobile | | |
| Logging and detection | | |
| Backups and data lifecycle | | |
| Exposure (ask the team) | | |
| Incident readiness (ask the team) | | |

## Inventory

- Stack:
- User types and how accounts are created:
- Tenants (for example embassy, ministry, school) and how a record is tied to one:
- Data classes:
- External integrations, webhooks and AI features:

### Endpoints

| Method | Path | Handler | Auth | Role check | Owner/tenant scope | Public list | Matrix row | Finding |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | yes/no | yes/no | yes/no | yes/no/n/a | yes/no | F-... |

Endpoints the front end calls that are not in the server routes:

## Scans run

| Tool | Version | Command | Result | Confirmed findings |
| --- | --- | --- | --- | --- |
| gitleaks | | | | |
| semgrep (company rules) | | | | |
| osv-scanner | | | | |
| trivy | | | | |
| zizmor | | | | |
| check_unicode | | | | |

Tools not available, and what that leaves unchecked:

## Questions for the team

<Things code cannot answer: public hostnames, VPN or zero-trust for admin apps, legacy services still deployed, backups, who can deploy.>

## Not covered

<Everything skipped or not verifiable, and why. An honest gap here is better than a false "covered" above.>
