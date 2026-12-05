# Architecture and decisions

Browser → Next.js App Router → server-only `/api/profile` proxy → FastAPI → SQLAlchemy → PostgreSQL.

The user approved Next.js, FastAPI, PostgreSQL, and synthetic-only scope for the first milestone. There was no existing repository or code to preserve. The app is deliberately a web foundation; mobile and production deployment remain undecided.

## Boundaries

- Frontend components handle layout, input, loading, empty, saved, and unavailable states.
- `frontend/lib/api.ts` holds the browser contract. The browser receives no API token.
- `app/api/profile/route.ts` forwards only the fixed profile endpoint, checks local host and same-origin mutations, caps writes at 2 KiB, and times out upstream calls.
- FastAPI modules separate configuration, authentication, schemas, models, database sessions, and routes.
- An injectable identity dependency owns the subject; neither profile IDs nor client-supplied ownership are accepted.
- SQLAlchemy sessions are request scoped. Alembic is the only schema creation mechanism; startup does not mutate the database.

## Decisions

Only display name is collected. Identity is represented as an external subject rather than an email/password user table until an authentication provider is selected. Future identity providers replace the dependency and require migrations if subject mapping changes.

Development identity is off by default and requires an explicit random token to enable. Production startup fails even when development auth is disabled because no production adapter exists. The local frontend has no login and represents one synthetic person.

PostgreSQL is the application database. SQLite is used for fast isolated tests and the current sandbox preview because PostgreSQL shared memory is blocked. The generated local environment explicitly selects this fallback; PostgreSQL remains the standard configuration. The optional embedded-postgres package launches a real PostgreSQL 17 binary for machines without Docker; it is not a production dependency. The standard Docker Compose alternative exposes the same local port.

No AI, OCR, clinical reference, hosting, or authentication provider is selected. Introducing empty provider mocks would suggest capabilities that do not exist, so provider service interfaces will be added at the respective milestones with explicit failure states and validated contracts.

No browser local storage contains profile data. Sensitive API responses are no-store. Server-rendered shell contains no patient data; profile retrieval occurs through the local proxy.

## Next milestones

1. Choose authentication and document formats, then implement authorized private storage and file validation.
2. Choose OCR and implement source locations, confidence, field review, corrections, rejection, and conflict handling.
3. Approve clinical sources and structured explanation contracts before connecting an AI provider.
4. Implement sourced recovery tasks and patient-reported history after check-in fields are agreed.
5. Clinical evaluation, privacy/retention decisions, security review, and controlled pilot deployment.

Reference documentation: https://nextjs.org/docs/app/getting-started/installation and https://fastapi.tiangolo.com/tutorial/sql-databases/.
