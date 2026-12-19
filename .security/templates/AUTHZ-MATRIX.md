# Authorization test matrix

Copy to `docs/security/AUTHZ-MATRIX.md`. One row per endpoint that reads or changes data (R52).
Write the expected result before writing the test. Every row maps to automated tests.
**A new data endpoint without a row and its tests fails review.**

Expected values: `401`, `403`, `404`, `200 own only`, `capped`, `ignored` (field silently not applied), `rejected` (400/422), `single` (replay does not apply twice), `n/a` (with a reason in Notes).

| Endpoint | Method | Allowed actors | Owner/tenant scope | No token | Wrong role | Other user's record | Other tenant's record | id 0 / null / list / all | Extra fields (role, status, price, ownerId, tenantId) | Page size 100000 | Replay | Response has no secrets or extra personal fields | Test file | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| /api/applications | GET | officer | own embassy | 401 | citizen 403 | n/a | empty list | capped | n/a | capped | n/a | yes | `tests/authz/applications.test.ts` | |
| /api/applications/{id} | GET | officer, owner | own embassy or own | 401 | partner 403 | 404 | 404 | 400 | n/a | n/a | n/a | yes | | |
| /api/admin/users | POST | admin | all | 401 | officer 403 | n/a | n/a | n/a | role ignored unless admin grants it | n/a | single | yes | | |

Coverage: <N> of <M> data endpoints have rows and passing tests. Gaps: <list, and why>.
