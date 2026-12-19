# Audit plan: <project> (<YYYY-MM-DD>)

Gate 2. Written after the brief is accepted and before the audit runs. A developer reads it and says "proceed" or changes the scope.

## Order

1. <crown jewels and internet-facing parts first, e.g. "applicant API, payment callback">
2. <admin and staff functions>
3. <everything else>

## Areas

| Area (Phase 3 table) | Applies? | Reason if not |
| --- | --- | --- |
| Every endpoint | yes | |
| ... | | |

## Scanners

Available: <list with versions>. Missing: <list, and what that leaves unchecked>.

## Stack-specific risks to look for

- <e.g. Supabase RLS off on some tables; old ASMX service; shared Keycloak realm for staff and public>

## How a large repository is split

<"Not needed", or parts and order.>

## Optional staging test (not part of the read-only audit)

<"Not requested", or: written permission from <name>, environment, test accounts, synthetic data, rate limit. See AUDIT.md section 6.>
