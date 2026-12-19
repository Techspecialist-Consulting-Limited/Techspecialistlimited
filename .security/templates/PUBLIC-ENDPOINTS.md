# Public endpoints

Every endpoint that does NOT require authentication must be listed here, with a reason. Anything not listed must require a valid token (R4). Changes to this file need the security owner's review (CODEOWNERS).
Webhooks and payment callbacks are listed here too, with how their signature is verified (R62).

| Method | Path | Why it is public | Rate limited | Signature check (webhooks) | Added by / date |
| --- | --- | --- | --- | --- | --- |
| GET | /health | Load balancer health check; returns no data | yes | n/a | |
