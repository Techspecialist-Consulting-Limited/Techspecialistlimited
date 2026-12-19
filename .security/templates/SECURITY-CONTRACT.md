# Security contract: <feature>

Write this **before** coding any sensitive feature: authentication, password reset or OTP, payments or refunds, approvals, exports, file download, admin or role management, anything touching personal, identity or top-tier data. Save as `docs/security/contracts/<feature>.md` and link it from the PR.
For other features, put the three-line version in the PR description instead:

```
Actor: <who calls this>   Scope: <which records: own, own tenant, all>   Abuse case: <the worst misuse and what stops it>
```

## Full contract

| Item | Answer |
| --- | --- |
| Feature | |
| Actors allowed | <roles> |
| Tenant and owner scope | <how each query is filtered, from the verified session (R58, R59)> |
| Actions allowed per actor | |
| Fields the client may set | <allowlist> |
| Fields the client may never set | <e.g. role, status, price, fee, ownerId, tenantId, approval state, balance (R60)> |
| Fields returned | <explicit response schema; nothing secret (R19, R20)> |
| Limits | <page size, rate limit, file size (R11, R22)> |
| Audit events | <who, what, record, old and new value (R39)> |
| Second approver needed? | <yes/no (R17)> |
| External calls | <services, webhooks; signature and idempotency (R62)> |

## Abuse cases and the control that stops each

| Abuse case | Control | Test |
| --- | --- | --- |
| User changes the ID in the URL to another user's record | Query scoped by owner (R59) | matrix row, "other user's record" |
| | | |

## Authorization matrix rows

<Rows added to docs/security/AUTHZ-MATRIX.md for this feature.>
