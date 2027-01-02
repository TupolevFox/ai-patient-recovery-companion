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

## Care details (milestone 2)

All require the bearer token, scope to the current identity, reject unknown fields (422), and return no-store responses. Fields and limits are in `docs/data-model.md`.

| Method | Path | Result |
|---|---|---|
| GET | /diagnoses, /medications, /instructions | 200 list of the identity's entries, oldest first |
| POST | /diagnoses, /medications, /instructions | 201 created entry |
| PUT | /diagnoses/{id}, /medications/{id}, /instructions/{id} | 200 updated entry; 404 if not owned |
| DELETE | /diagnoses/{id}, /medications/{id}, /instructions/{id} | 204; 404 if not owned |
| GET | /context/me | 200 patient context; 404 if not recorded |
| PUT | /context/me | 200 created/updated context |

Writes accept an optional `X-Demo-Role` header, `patient` (default) or `clinician`; any other value returns 422. It sets `provenance` on the entry. A patient updating or deleting a clinician-entered entry gets 403. A second diagnosis for the same condition returns 409. Responses include `id`, the entry fields, `provenance`, `created_at`, and `updated_at`, never ownership. The role header is a demo control, not access control.

The frontend exposes these as `/api/care/<path>` (GET, POST, PUT, DELETE). The proxy forwards only the fixed paths above (other paths return 404), passes `X-Demo-Role` through, caps bodies at 8 KiB, and applies the same host, origin, media type, and timeout checks as `/api/profile`.

## Condition library (milestone 3)

Both require the bearer token and return no-store responses. The content is the same for every identity.

| Method | Path | Result |
|---|---|---|
| GET | /conditions | 200 list of the five conditions: `condition_id`, `title`, `framing`, `review_status` |
| GET | /conditions/{condition_id} | 200 stored document (format in `docs/content-library.md`); 404 if not in the library |

The frontend exposes them as `/api/care/conditions` and `/api/care/conditions/<id>` through the same proxy; ids must match `[a-z0-9_]{1,40}`.

## Personal layer (milestone 4)

| Method | Path | Result |
|---|---|---|
| GET | /conditions/{condition_id}/personal | 200 personal notes for that page; 404 if not in the library |

Requires the bearer token, reads only the identity's own entries, and returns no-store. The response has `condition_id`; `recorded` (whether the identity has this diagnosis); `instructions` (the identity's instructions for this condition plus those with no condition, clinician-entered first, each with provenance); and `warnings`, each with `rule`, `text`, `sources` (`publisher`, `title`, `url`), and `flags` (indexes into the document's `do_avoid` items to mark "check with your clinician"). Rules are listed in `docs/content-library.md`.

The frontend proxy allows `/api/care/conditions/<id>/personal`.

## Recovery plans (milestone 5)

| Method | Path | Result |
|---|---|---|
| GET | /plans | 200 the identity's plans (`condition_id`, `started_on`, `current_stage`) |
| POST | /plans | 201 plan; 422 if the diagnosis isn't recorded or a field is invalid; 409 if a plan already exists |
| GET | /plans/{condition_id} | 200 plan; 404 if none |
| PUT | /plans/{condition_id} | 200 plan with the new `started_on` and `current_stage`; 422 for a stage outside the timeline or a future date |
| DELETE | /plans/{condition_id} | 204; also deletes the plan's ticks |
| PUT | /plans/{condition_id}/checks | 204; body `task_key`, `done_on`, `done` (idempotent); 422 for an unknown task, a future date, or a date before the plan started |

All require the bearer token, read only the identity's own rows, and return no-store. A plan response adds `title`, `framing`, `review_status`, `stages` (the stored timeline), `tasks` (each with `key`, `kind` daily or once, `text`, `detail`, `category`, `source` library or care_team, and `provenance` for care team tasks), `checks` (all one-off ticks and daily ticks from the last 14 days), and `get_help` (always included).

The frontend proxy allows `/api/care/plans`, `/api/care/plans/<id>`, and `/api/care/plans/<id>/checks`.

## Check-ins (milestone 6)

| Method | Path | Result |
|---|---|---|
| GET | /plans/{condition_id}/check-ins | 200 the plan's check-ins, newest first; 404 if there is no plan |
| PUT | /plans/{condition_id}/check-ins/{day} | 200 the saved check-in (creates or replaces that day's); 422 for a future day, a day before the plan started, a rating outside 0–10, or an unknown or repeated symptom or warning-sign index |
| DELETE | /plans/{condition_id}/check-ins/{day} | 204; 404 if there is no check-in that day |

`day` is `YYYY-MM-DD`. The PUT body is `feeling` (0–10, required), `compared` (`better`, `same`, `worse`, or null), `symptoms` and `warning_signs` (index lists into the condition document's `symptoms` and `get_help`), and `note` (optional, up to 500 characters). A check-in returns `day`, `feeling`, `compared`, `symptoms` (text), `warning_signs` (`level` and `text`, emergency first), `note`, `provenance`, and `updated_at`, and nothing else: no score, status, or assessment. Same authentication, ownership, and no-store rules as plans.

The frontend proxy allows `/api/care/plans/<id>/check-ins` and `/api/care/plans/<id>/check-ins/<YYYY-MM-DD>`.

## My data (milestone 6)

| Method | Path | Result |
|---|---|---|
| GET | /my-data | 200 `{exported_at, records}`: every row stored for the caller, grouped as `profile`, `context`, `diagnoses`, `medications`, `instructions`, `recovery_plans`, `task_checks`, `check_ins`, each a list ordered by `created_at`, without `owner_subject` |
| DELETE | /my-data | 204; deletes every row the caller owns in those tables, including clinician-entered ones; 403 for the clinician demo role |

Only the caller's own rows are read or deleted. Same authentication and no-store rules as the other endpoints. The frontend proxy allows `/api/care/my-data`.
