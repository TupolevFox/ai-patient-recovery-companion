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
