# Architecture and decisions

Browser → Next.js App Router → server-only `/api/profile` proxy → FastAPI → SQLAlchemy → PostgreSQL.

The user approved Next.js, FastAPI, PostgreSQL, and synthetic-only scope for the first milestone. There was no existing repository or code to preserve. The app is deliberately a web foundation; mobile and production deployment remain undecided.

## Boundaries

- Frontend components handle layout, input, loading, empty, saved, and unavailable states.
- `frontend/lib/api.ts` holds the browser contract. The browser receives no API token.
- `lib/proxy.ts` holds the shared proxy checks: local host, same-origin mutations, JSON media type, a streamed body cap, and an upstream timeout. `app/api/profile/route.ts` forwards only the fixed profile endpoint (2 KiB cap); `app/api/care/[...path]/route.ts` forwards only an allowlist of care-details paths (8 KiB cap).
- FastAPI modules separate configuration, authentication, schemas, models, database sessions, and routes.
- An injectable identity dependency owns the subject; neither profile IDs nor client-supplied ownership are accepted.
- SQLAlchemy sessions are request scoped. Alembic is the only schema creation mechanism; startup does not mutate the database.

## Decisions

Only display name is collected. Identity is represented as an external subject rather than an email/password user table until an authentication provider is selected. Future identity providers replace the dependency and require migrations if subject mapping changes.

Development identity is off by default and requires an explicit random token to enable. Production startup fails even when development auth is disabled because no production adapter exists. The local frontend has no login and represents one synthetic person.

PostgreSQL is the application database. SQLite is used for fast isolated tests and the current sandbox preview because PostgreSQL shared memory is blocked. The generated local environment explicitly selects this fallback; PostgreSQL remains the standard configuration. The optional embedded-postgres package launches a real PostgreSQL 17 binary for machines without Docker; it is not a production dependency. The standard Docker Compose alternative exposes the same local port.

No OCR, hosting, or authentication provider is selected. Introducing empty provider mocks would suggest capabilities that do not exist, so provider service interfaces will be added at the respective milestones with explicit failure states and validated contracts.

The product starts from a diagnosis entered by a clinician or patient, not from uploaded documents. Condition content is a stored library generated offline from approved sources (Claude via the Anthropic API, used only by a developer script); the app never calls an AI provider at runtime. Version 1 covers five conditions. See `docs/content-library.md` for the library design and `docs/safety-policy.md` for content rules. Document upload and OCR move to a later milestone.

No browser local storage contains profile data. Sensitive API responses are no-store. Server-rendered shell contains no patient data; profile retrieval occurs through the local proxy.

## Next milestones

Milestones 1 (synthetic profile foundation), 2 (care details), 3 (condition library), 4 (personal layer), and 5 (recovery plan) are complete. Milestone 6 is in progress: symptom check-ins, privacy controls, the security review, and the retention decision are done.

2. **Diagnosis and context entry (no AI) — done.** Diagnoses (picked from the five), medications as prescribed, clinician instructions, and patient context, each recording whether a clinician or the patient entered it. A demo clinician/patient role switch stands in for real logins. Same owner-scoped, validated, no-store pattern as profiles.
3. **Condition library — done.** Content schema, offline generation script, safety checks, the five stored condition documents (unreviewed), the `/conditions` API, and the explanation page.
4. **Personal layer — done.** Seven fixed, sourced, tested rules for the patient's other conditions, medications, allergies, and pregnancy, which add notes and mark do/avoid items; clinician instructions shown first.
5. **Recovery plan — done.** Per-condition plans built from the stored timeline and advice: stages the patient chooses (never computed), a daily checklist with a seven-day view, and checkpoints (care team instructions first). Warning signs always shown.
6. **Later — in progress.** Symptom check-ins are done: a private daily diary per plan that repeats the stored advice for any warning sign the patient ticks, with no scoring or thresholds. Privacy controls are done: the patient can download all their data as JSON or delete all of it. A security review is done (`docs/security-review.md`): it added a Content-Security-Policy and fixed two smaller issues. Retention is decided: data is kept until the patient deletes it, and deleting includes clinician-entered records (`docs/data-model.md`). Still to do: real authentication with roles, document upload and OCR, clinical review of all content (including the check-in wording), a repeat security review once real sign-in exists, and a controlled pilot.

Reference documentation: https://nextjs.org/docs/app/getting-started/installation and https://fastapi.tiangolo.com/tutorial/sql-databases/.
