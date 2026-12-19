# Pre-handback checklist (every task)

Run this on every file you changed before you hand work back or open a PR. Any "no" must be fixed or reported.

## Every data endpoint you added or changed
- [ ] Requires authentication, or is listed in `PUBLIC-ENDPOINTS.md` with a reason (R4)
- [ ] Checks role on the server (R13)
- [ ] Query is scoped by owner or tenant from the verified session; no fetch by ID alone (R58, R59)
- [ ] Takes identity, role and tenant only from the verified session (R14)
- [ ] Accepts only allowlisted fields; role, status, price, owner, tenant and approval fields cannot be set by the client (R60)
- [ ] Returns an explicit schema with no secrets, hashes, codes or extra personal fields (R19, R20)
- [ ] Has a page-size cap if it lists or searches; export is a separate logged permission (R22)
- [ ] **Has a row in `docs/security/AUTHZ-MATRIX.md` and automated tests for it (R52). A new data endpoint without a row fails review.**

## Sensitive features
- [ ] Security contract written (`docs/security/contracts/`) or three-line contract in the PR
- [ ] OTP, reset and verification codes: hashed, single use, short-lived, attempt-limited, never returned (R61)
- [ ] Webhooks and payment callbacks: signature, amount and reference checked, idempotent, replay-safe (R62)
- [ ] File upload checked by bytes; download rechecks authorization; short-lived signed URLs (R63)
- [ ] High-impact actions need a second approver and are audit-logged (R17, R39)

## Every change
- [ ] No literal secrets anywhere, including tests and examples (R26)
- [ ] Nothing secret exposed to the browser or mobile app (R27)
- [ ] Queries parameterized; no shell with user input (R31, R32)
- [ ] Output escaped; no unsanitized HTML, Markdown or SVG sinks (R33, R65)
- [ ] Server-side URL fetches allowlisted, including redirects (R34, R64)
- [ ] No secrets or personal data in logs, fixtures or screenshots (R38, R67)
- [ ] New packages, MCP servers or external APIs approved by the developer, verified, pinned and listed in the summary (R40, R41, R42)
- [ ] Protected paths touched are listed at the top of the summary (R44)
- [ ] No auth, check, test, scanner rule or header was removed or loosened (R66)
- [ ] Nothing connects to production (R45)
- [ ] GOV or unconfirmed tier: rules R54 to R57 checked

## Summary
- [ ] Summary uses the format in `.security/START-HERE.md` step 3, including "Not done or not verified" (R53)
- [ ] Does not say the app "is secure"
