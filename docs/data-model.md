# Data model

Migration `0001` creates `patient_profiles`:

| Field | Type | Constraints / meaning |
|---|---|---|
| id | varchar(36) | UUID string primary key, assigned by application |
| owner_subject | varchar(255) | Unique, not null, derived from trusted identity dependency |
| display_name | varchar(80) | Not null, validated and trimmed on API input |
| created_at | timezone-aware timestamp | UTC, assigned at creation |
| updated_at | timezone-aware timestamp | UTC, updated on changes |

At most one profile belongs to a subject. Queries always filter by that subject. API provenance is `patient_entered`; this name has no clinical status.

Milestone 1 stores only this table. Milestone 2 adds the care-details tables below, milestone 5 the recovery-plan tables, and milestone 6 check-ins. Uploaded files and AI outputs are not stored and still require explicit design before implementation. Patient-entered corrections must remain distinguishable from clinician-authored source text.

## Care details (migration `0002`, milestone 2)

Four tables, each with `id`, `owner_subject` (indexed, from the trusted identity dependency, never returned), `provenance`, `created_at`, and `updated_at`. Queries always filter by subject.

`provenance` is `clinician_entered` or `patient_entered`, taken from the validated `X-Demo-Role` header, never from the request body. A patient cannot update or delete a clinician-entered row (403), so clinician-authored data stays distinguishable. A clinician who edits a patient-entered row makes it `clinician_entered`.

| Table | Fields | Constraints / notes |
|---|---|---|
| `diagnoses` | `condition_id` (varchar 40), `diagnosed_on` (date, optional), `severity_or_stage` (varchar 80, optional) | `condition_id` is one of the five library ids in `docs/content-library.md`; unique per subject; date not in the future |
| `medications` | `name` (120), `dose` (80), `schedule` (120), `started_on` (date, optional) | Stored exactly as entered; the app never suggests values |
| `clinician_instructions` | `text` (up to 1,500 characters), `condition_id` (optional library id) | Shown first on condition pages and as plan checkpoints; always takes precedence |
| `patient_context` | `age_range`, `sex`, `pregnancy` (fixed choices, optional), `other_conditions` (free text, 300), `allergies` (free text, 300) | One row per subject |

`other_conditions` is free text for conditions outside the five (the five are recorded as diagnoses). The milestone 4 rules read it as text, for high blood pressure and kidney conditions only; no structured fields were added.

Rolling back `0002` drops these four tables and all their records.

## Recovery plans (migration `0003`, milestone 5)

Both tables have the same owned columns as the care-details tables.

| Table | Fields | Constraints / notes |
|---|---|---|
| `recovery_plans` | `condition_id` (varchar 40), `started_on` (date), `current_stage` (integer) | Unique per subject and condition; needs a recorded diagnosis for that condition; `current_stage` indexes the condition's stored timeline and is chosen by the patient, never computed |
| `task_checks` | `plan_id` (foreign key, cascade), `task_key` (varchar 80), `done_on` (date) | Unique per plan, task, and day; date not in the future or before `started_on` |

Tasks are not stored: they come from the condition document and the user's instructions when the plan is read. `task_key` is `daily:<n>` (a do/avoid item), `once:support:<n>` (a support item), or `once:instruction:<id>`. A later content version that reorders items would orphan old ticks; they are harmless but would no longer show. Deleting a plan deletes its ticks. Rolling back `0003` drops both tables.

## Check-ins (migration `0004`, milestone 6)

`check_ins` has the same owned columns plus:

| Field | Type | Notes |
|---|---|---|
| `plan_id` | foreign key to `recovery_plans`, cascade | Unique with `day`: one check-in per plan per day |
| `day` | date | Not in the future or before the plan started |
| `feeling` | integer 0–10 | The patient's own rating; never scored or compared to a threshold |
| `compared` | `better`, `same`, `worse`, or null | The patient's own comparison with their last check-in |
| `symptoms` | JSON list of text | The condition's listed symptoms the patient ticked, stored as the text they saw |
| `warning_signs` | JSON list of `{level, text}` | The condition's warning signs the patient ticked, emergency first, stored as text |
| `note` | text, up to 500 characters, optional | Not interpreted |

Symptoms and warning signs are submitted as indexes into the current condition document but stored as text, so history stays accurate if the content changes. Deleting a plan deletes its check-ins. Rolling back `0004` drops the table.

## Export and deletion (milestone 6)

`GET /my-data` returns every row the caller owns across these tables; `DELETE /my-data` deletes them, check-ins and ticks first, then plans, care details, context, and the profile, because SQLite does not enforce the cascades. There is no soft delete or in-app backup, so deletion is permanent. Retention (decided 2 January 2027): data is kept until the patient deletes it, with no automatic expiry, and deleting removes clinician-entered records too. This app is not the medical record; the care team's official copy lives in their own clinical system. Confirm both rules against the launch jurisdiction's requirements before real patients use the app.

Condition content is not stored in the database. It lives as reviewed JSON files committed to the repository (see `docs/content-library.md`), validated by schema in backend tests.

Apply with `alembic upgrade head`. Rolling back with `alembic downgrade base` deletes the profile table and all its records; use only on disposable development/test databases.
