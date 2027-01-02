# AI Patient Recovery Companion

Milestone 1: a working local foundation for synthetic data. Next.js / React / TypeScript frontend, FastAPI / SQLAlchemy backend, PostgreSQL persistence, and Alembic migrations.

## Implemented

- Responsive welcome, onboarding, dashboard, and profile editing screens.
- Create, read, and update one fictional profile across reloads and API restarts.
- Server-side identity ownership, request validation, no-store responses, bounded proxy request sizes, and same-origin mutation checks.
- Development-only authentication adapter; production startup explicitly refused.
- PostgreSQL migration and tests for persistence, isolation, malformed inputs, unavailable storage, and configuration safeguards.
- Care details page (milestone 2): record diagnoses (from the five supported conditions), medications as prescribed, clinician instructions, and optional patient context. A demo patient/clinician switch records who entered each item; a patient cannot change a clinician's entries.
- Condition guide (milestone 3, `/conditions`): general explanations for the five conditions (what's happening in the body, symptoms and why, do/eat/avoid and why, timeline, and when to get help), with citations. Recorded diagnoses are listed first. The content is stored and marked as not yet reviewed by a clinician.
- Personal notes (milestone 4): each condition page shows the user's care team instructions first, then notes from fixed, sourced rules based on recorded medicines, conditions, allergies, and pregnancy (for example ibuprofen with high blood pressure, or antacids with iron), and marks related advice "Check with your clinician".
- Recovery plan (milestone 5, `/plan`): for each recorded diagnosis, stages the patient picks themselves, a daily checklist with a seven-day view, and one-off checkpoints with care team instructions first. When to get help is always shown.
- Check-ins (milestone 6, `/check-ins`): a private daily diary per plan with your own 0–10 rating of how you feel, better/same/worse, the condition's listed symptoms you noticed, and notes, plus a history. Ticking one of the condition's warning signs immediately shows that sign's stored advice. Nothing is scored or triaged, and nobody is notified.
- Your data (milestone 6, on `/onboarding`): download everything stored for you as one JSON file, or delete all of it after a confirmation step. Deleting includes entries made in the clinician view and can't be undone.

Document uploads and OCR are **not implemented**. The interface labels them Planned or Soon. The app generates no medical content at runtime.

## Where it's going

A clinician or patient enters a diagnosis they have already been given. The companion explains what is happening in the body, the symptoms that may arise and why, what to do, eat, and avoid and how each affects the condition, the recovery timeline, and when to get help. It never diagnoses or prescribes. Content comes from a stored, sourced library generated offline, not from live AI answers. Version 1 covers five conditions: iron-deficiency anemia, type 2 diabetes, hypertension, community-acquired pneumonia treated at home, and laparoscopic appendectomy recovery. See `docs/architecture.md` (roadmap), `docs/content-library.md`, and `docs/safety-policy.md`.

## Requirements

Node.js 20.9+ (tested with Node 24), Python 3.11+ (tested with 3.13), uv, and PostgreSQL 17. PostgreSQL can run through Docker Compose or the optional project-local development launcher below. No AI/OCR account is needed.

Run all commands from this project directory unless a `cd` is shown.

## Current preview configuration

This workspace’s generated `.env` uses `sqlite:///./demo.db` for the local preview because the execution sandbox denied PostgreSQL shared-memory creation. The persistent profile flow is verified with SQLite. PostgreSQL configuration and migrations are provided, but PostgreSQL runtime verification remains outstanding. To switch, set `DATABASE_URL` to the PostgreSQL value in `backend/.env.example`, start PostgreSQL, and rerun migrations. Data is not automatically transferred between databases.

For a fresh source checkout without PostgreSQL, run `python3 scripts/configure.py --sqlite` instead of the default configuration command. For the current SQLite preview, skip starting PostgreSQL and run the API and frontend commands below. SQLite is a demo/testing fallback, not a change to the proposed deployment architecture.

## Setup

```sh
python3 scripts/configure.py
npm ci --prefix frontend
uv sync --project backend --locked
```

The configuration script generates one random development token and writes matching backend `.env` and frontend `.env.local` files with owner-only permissions. It leaves existing files untouched. Never commit these files. Database defaults are local-only demonstration credentials.

### Start PostgreSQL (choose one)

Docker option:

```sh
docker compose up -d database
```

Without Docker, use the optional development launcher (downloads platform-specific PostgreSQL binaries):

```sh
npm ci --prefix dev-tools
node dev-tools/postgres.mjs
```

Keep that terminal open. It binds PostgreSQL to `127.0.0.1:55432`, stores data in ignored `dev-tools/.data/`, and creates `companion` plus a separate `companion_test` database. Ctrl+C stops it while retaining the data. Do not run both database options on the same port.

### Migrate and start the API

In a second terminal:

```sh
cd backend
uv run alembic upgrade head
uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

### Start the interface

In a third terminal:

```sh
cd frontend
npm run dev
```

Open http://127.0.0.1:3000. Choose “Set up my demo profile”, enter a fictional name, acknowledge synthetic use, and save. Reload the dashboard to verify persistence. The API readiness endpoint is http://127.0.0.1:8000/ready; interactive API documentation is at `/docs`.

## Verification

```sh
cd backend
uv run pytest -q
```

Default tests use isolated temporary SQLite databases for speed. The checked local preview also uses SQLite due to the sandbox limitation above. For the same suite against a **disposable PostgreSQL database**:

```sh
TEST_DATABASE_URL=postgresql+psycopg://companion:companion_local@127.0.0.1:55432/companion_test uv run pytest -q
```

The PostgreSQL test suite applies and rolls back migrations; never point it at application or real-patient data.

With both servers running, `python3 scripts/smoke.py` checks the live proxy using a fictional profile.

Frontend:

```sh
cd frontend
npm run build
npm run typecheck
```

For a local production-compiled preview, use `npm run start` after building. Backend application mode remains development. Production deployment is unsupported at this milestone.

## Scope and decisions

See `docs/architecture.md`, `docs/api-specification.md`, `docs/data-model.md`, `docs/safety-policy.md`, `docs/content-library.md`, `docs/environment.md`, and `docs/verification.md`.

This is a single-user local demo, not real authentication or a clinical product. The same-origin frontend proxy uses the server token to reach the API; anyone who can access this local frontend shares its synthetic identity. Both servers must remain bound to loopback. No patient information should be entered.
