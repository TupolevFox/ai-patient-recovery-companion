# API specification

FastAPI exposes OpenAPI at `/openapi.json` and interactive docs at `/docs` during local development.

| Method | Path | Authentication | Result |
|---|---|---|---|
| GET | /health | None | 200 liveness and synthetic-only mode |
| GET | /ready | None | 200 if profile table is queryable, otherwise 503 |
| GET | /profiles/me | Bearer token | 200 current identity’s profile; 404 if absent |
| PUT | /profiles/me | Bearer token | 200 created/updated profile |

PUT accepts `{"display_name":"Alex Demo"}`. Name is trimmed and must contain 1–80 characters. Unknown fields are rejected. Response fields: `id`, `display_name`, `created_at`, `updated_at`, and `provenance` (`patient_entered`). Ownership is not included in the response.

Authentication failures return 401; disabled identity returns 503. Validation failures return 422. A concurrent first-create uniqueness conflict returns 409 and can be retried. Database errors return 503 without raw SQL or connection details. Responses include `Cache-Control: no-store`.

The frontend exposes GET/PUT `/api/profile` only. It attaches the token server-side. It rejects nonlocal hosts (403), cross-origin/missing-origin writes (403), non-JSON writes (415), and bodies above 2 KiB (413). Upstream timeout/unavailability returns 503. This proxy is a local demo convenience, not a production authentication boundary.

## Planned (milestones 2–4) — not implemented

All require the bearer token, scope to the current identity, reject unknown fields, and return no-store responses. Writes record `provenance` from the demo role switch.

| Method | Path | Milestone | Result |
|---|---|---|---|
| GET, POST | /diagnoses | 2 | List or add the identity's diagnoses; `condition_id` must be a library id (422 otherwise) |
| PUT, DELETE | /diagnoses/{id} | 2 | Update or remove one owned diagnosis; 404 if not owned |
| GET, POST | /medications | 2 | List or add medications as prescribed |
| PUT, DELETE | /medications/{id} | 2 | Update or remove one owned medication |
| GET, POST | /instructions | 2 | List or add clinician instructions |
| PUT, DELETE | /instructions/{id} | 2 | Update or remove one owned instruction |
| GET, PUT | /context/me | 2 | Read or save patient context |
| GET | /conditions | 3 | The five supported conditions with framing and review status |
| GET | /conditions/{condition_id} | 3 | Stored content for one condition (format in `docs/content-library.md`) |
| GET | /conditions/{condition_id}/personal | 4 | The identity's clinician instructions plus conflict-rule warnings for that condition |

The frontend proxy will forward each of these fixed paths with the same host, origin, size, and timeout checks as `/api/profile`.
