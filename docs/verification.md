# Verification — milestone 6 (security review), 2 January 2027

- Review findings and accepted risks are in `docs/security-review.md`.
- Live proxy probes: cross-origin and missing-origin writes 403; a non-local `Host` header 403; encoded traversal paths 404; an invalid role 422; a non-JSON body 415; an oversized body 413; the backend without the token 401. The frontend, backend, and database listen on 127.0.0.1 only.
- The fixes: pages now send the Content-Security-Policy and Permissions-Policy headers; every page (overview, condition guide, plan, check-ins, profile) loads and works with no CSP violations, and the development hot-reload connection still opens. A 1,500-character Chinese instruction (4,512 bytes) now reaches the backend instead of being refused as too long, while a 9 KiB body is still refused. The content generator refuses a redirect to another host or to plain http (checked with a stubbed response, no network).
- `npm audit` (frontend and dev-tools) and `uv audit` (backend): no known vulnerabilities. 118 backend tests pass; `npm run typecheck` passes.

Not verified: the production build under the stricter production CSP (no `eval`), and PostgreSQL.

# Verification — milestone 6 (privacy controls), 2 January 2027

- 118 backend tests (111 existing, 7 new): the export is empty when nothing is stored and otherwise holds one of every record type, keeping clinician provenance and leaving out the owner identifier; deleting removes every record, including clinician-entered ones, and repeating it still succeeds; the clinician demo role can't delete (403); one identity's export and delete never see or touch another identity's records; both endpoints require authentication.
- `npm run typecheck` passes. No migration (no new tables).
- Browser (development server), with the demo database backed up first and restored afterwards: Download produced `recovery-companion-data-2027-01-02.json` holding the demo records (checked by intercepting the link, so no file was written); the delete confirmation opens with focus on Cancel, and Cancel returns focus to the button; confirming deleted everything, the export then came back empty, and the page returned to the new-profile state; at 375px there is no horizontal overflow; no console errors.

Not verified: very large check-in histories (the export is one response), PostgreSQL, and the production build. No retention period has been decided.

# Verification — milestone 6 (check-ins), 1 January 2027

- 111 backend tests (92 existing, 19 new): a check-in needs a plan; symptoms and warning signs are stored as the text reported, with emergency signs first; the response carries only what was reported (no score or assessment); one check-in per day, updated in place, history newest first; ratings outside 0–10, fractional ratings, unknown or repeated indexes, unknown fields, over-long notes, future days, and days before the plan started are rejected; deleting a check-in and deleting a plan both remove check-ins; every endpoint requires authentication.
- Migration `0004` applied to the demo SQLite database. `npm run typecheck` passes.
- Browser (development server, after a restart to clear a stale server render): ticking an emergency warning sign shows "Seek emergency care now" with the stored text above the form immediately, before saving; a saved check-in survives a reload, refills the form for that day, and appears in the history with the emergency sign highlighted; deleting it through the page works; at 375px there is no horizontal overflow and the 0–10 buttons wrap to 43×34px; no console errors.

Not verified: clinical review of the check-in wording, PostgreSQL runtime for migration `0004`, and the production build.

# Verification — milestone 5, 15 December 2026

- 92 backend tests (74 existing, 18 new): a plan needs a recorded diagnosis; stages, daily tasks, and warning signs come from the stored document; checkpoints put clinician instructions first and leave out other conditions' instructions; one plan per condition (409); the stage must be in the timeline and dates can't be in the future; ticks are idempotent, can be undone, and reject unknown tasks, future dates, dates before the plan started, and another condition's instruction; deleting a plan removes its ticks; every endpoint requires authentication.
- Migration `0003` applied to the demo SQLite database. `npm run typecheck` passes.
- Browser (development server): started hypertension and iron plans; the chosen stage and ticks survive a reload; the clinician instruction is the first checkpoint; the iron plan marks the antacid timing task "Check with your clinician"; at 375px the page has no horizontal overflow and the nav row scrolls to the new link; no console errors after a dev-server restart.

Not verified: clinical review, PostgreSQL runtime for migration `0003`, and the production build.

# Verification — milestone 4, 15 December 2026

- 74 backend tests (64 existing, 10 new): each of the seven rules fires on its intended inputs and stays quiet otherwise (including tramadol, antacids without iron, kidney notes on pages without potassium advice, and "None known" allergies); flags point at the intended do/avoid items; all rule text passes the content safety checks; stored content is unchanged after rules run; the personal endpoint returns the right instructions in clinician-first order, the right warnings, 404 for an unknown condition, and requires authentication.
- Each rule's source was checked on 15 December 2026 against the cited NHS or MedlinePlus page. The pages did not support diclofenac or tramadol, so those are left out.
- `npm run typecheck` passes. Proxy: `/api/care/conditions/hypertension/personal` returns 200; other sub-paths 404.
- Browser (development server): with a synthetic antacid added, the hypertension page shows the clinician instruction first, then the notes; the iron page marks the antacid timing item "Check with your clinician", with no console errors.

Not verified: clinical review of the rule wording, PostgreSQL runtime, and the production build.

# Verification — milestone 3, 15 December 2026

- 64 backend tests (46 existing, 18 new): all five documents load and pass the safety checks, with the expected framing; each check rejects a crafted unsafe change (unknown citation, medication change, dose, schedule, symptom called normal or safe to ignore, end date for a management condition, missing emergency entry, duplicate source id); the schema rejects uncited items, unknown categories, a missing section, and an invalid review status; the `/conditions` endpoints return the library, 404 for an unknown id, and require authentication.
- `npm run typecheck` passes.
- Live proxy checks: `/api/care/conditions` and `/api/care/conditions/hypertension` return 200; unknown id, uppercase id, and traversal paths return 404; POST returns 405.
- Generation script: an unapproved host is refused; page fetch, text and title extraction, and request building work up to the API call (checked with an invalid key, which returned 401).
- Browser (development server): recorded diagnoses listed first, condition switching, the unreviewed banner, all seven sections, management headings for type 2 diabetes, citation links to sources, emergency and clinician help lists, no console errors, and no horizontal overflow at 375px.

Not verified: the generation script against the live API, accuracy of the seed content against its cited pages (needs clinician review), PostgreSQL runtime, and the production build.

# Verification — milestone 2, 14 December 2026

- 46 backend tests on isolated SQLite databases (17 existing, 29 new): entry lifecycle and role provenance for diagnoses, medications, and instructions; patient blocked from changing clinician entries; duplicate diagnosis conflict; validation (unknown condition, future dates, unknown fields, length limits, invalid role); patient context rules; identity isolation; authentication on every new endpoint. Migration `0002` applied and rolled back by the test fixture.
- `npm run typecheck` passes.
- Live proxy checks: care paths forward correctly; non-allowlisted and encoded-traversal paths return 404; cross-origin writes 403; invalid role 422; 4 KiB body cap 413. The refactored profile proxy returns the same status codes as before, and `scripts/smoke.py` passes all 11 assertions.
- Browser (development server): add diagnoses as patient and clinician, clinician entries locked for the patient, medication, clinician instruction, patient context save, duplicate-diagnosis message, persistence after reload, and no horizontal overflow at 375px.

Not verified: PostgreSQL runtime (still SQLite only), the production build, and editing existing list entries in the UI (the API supports it; the UI offers add and remove only).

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
