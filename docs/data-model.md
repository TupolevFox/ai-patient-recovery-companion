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

No diagnoses, medicines, uploaded files, clinical instructions, AI outputs, or check-ins are stored in milestone 1. The planned design for diagnoses, medications, instructions, and patient context follows below; uploads and check-ins still require explicit design before implementation. Patient-entered corrections must remain distinguishable from clinician-authored source text.

## Planned (milestone 2) — not implemented

New tables, each owned through the profile and filtered by the trusted subject like `patient_profiles`. Every row records `provenance`: `clinician_entered` or `patient_entered`, set from the demo role switch, never from free client input. All have `id`, `created_at`, and `updated_at` as above.

| Table | Fields | Notes |
|---|---|---|
| `diagnoses` | `condition_id`, `diagnosed_on` (optional date), `severity_or_stage` (optional, short text) | `condition_id` must be one of the five library ids in `docs/content-library.md` |
| `medications` | `name`, `dose`, `schedule`, `started_on` (optional) | Stored exactly as prescribed; the app never suggests values |
| `clinician_instructions` | `text`, `condition_id` (optional) | Shown above generated content; always takes precedence |
| `patient_context` | `age_range`, `sex`, `pregnancy` (`yes` / `no` / `not_applicable`), `other_conditions` (list of library ids plus free text), `allergies` (free text) | One row per profile |

Condition content is not stored in the database. It lives as reviewed JSON files committed to the repository (see `docs/content-library.md`), validated by schema in backend tests.

Apply with `alembic upgrade head`. Rolling back with `alembic downgrade base` deletes the profile table and all its records; use only on disposable development/test databases.
