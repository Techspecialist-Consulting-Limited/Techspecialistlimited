---
applyTo: "**"
---

# Security rules for all files

Read `.security/START-HERE.md` first and apply `.security/SECURITY-RULES.md` to every file you write or review. Key checks for code that handles requests or data:

- Server-side authentication on every route (R4) and authorization for the action, the specific record, its owner and tenant (R13, R58, R59).
- Never trust IDs, roles, tenants or claims from the client (R14). Allowlist the fields a client may set (R60).
- No secrets, OTPs, verification codes or password hashes in responses, front-end code, logs or the repository (R20, R26, R27).
- Parameterized queries (R31), escaped output (R33, R65), page-size caps (R22), generic errors (R23).
- New dependencies only with the developer's agreement, verified and pinned (R40, R41).
- Every data endpoint has an AUTHZ-MATRIX row and tests (R52).
- CI workflows: actions pinned to SHA, minimal permissions, no inline `${{ github.event.* }}` in `run:` (R43).
- Never edit `.security/`; it is replaced by the central sync.
