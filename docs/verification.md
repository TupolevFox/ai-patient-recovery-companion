# Verification — 15 November 2026

## Passed

- Next.js optimized production build, including TypeScript compilation.
- Explicit `npm run typecheck`.
- Frontend upgraded to Next.js 16.4.6 after audit findings; npm reports zero vulnerabilities in the installed frontend dependency tree.
- Configuration helper verified for matching tokens, owner-only file permissions, SQLite selection, and preserving existing files.
- 17 backend tests using isolated SQLite databases; migration upgrade/downgrade executed through Alembic.
- 11 live frontend-proxy assertions: successful save/read, stable ID, validation, unknown fields, cross-origin writes, missing-origin writes, invalid host, media type, body limit, and no-store policy.
- Browser: onboarding form, synthetic-use acknowledgement, save, navigation to personalized dashboard, and persistence after page reload.
- Layout inspected at the default browser size and at 390px/1440px; no horizontal document overflow at tested mobile/desktop widths.
- PostgreSQL migration SQL generated successfully in offline mode, with unique ownership and timezone-aware timestamp columns.

## Limitations

PostgreSQL runtime verification could not complete. The project-local PostgreSQL 17 binary was downloaded, but `initdb` failed when the sandbox denied `shmget` (shared-memory creation). No PostgreSQL server became available, so PostgreSQL integration tests failed during connection setup. The local demonstration uses persistent SQLite explicitly; this is not evidence of PostgreSQL runtime success.

Docker was unavailable. The optional embedded database launcher and Docker Compose setup are provided for use in an unrestricted local environment.

The backend test runner reports one upstream Starlette warning about future TestClient transport changes; tests pass. The frontend development watcher hit an environment open-file limit, so browser verification used the successful production build via `npm run start`.

No AI, OCR, clinical reasoning, patient authentication, or clinical safety validation is claimed. No deployment was performed. The app remains a single-user synthetic foundation.
