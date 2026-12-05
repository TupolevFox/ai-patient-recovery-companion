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

No diagnoses, medicines, uploaded files, clinical instructions, AI outputs, or check-ins are stored in milestone 1. Their provenance and field-level review tables require explicit design before implementation. Patient-entered corrections must remain distinguishable from clinician-authored source text.

Apply with `alembic upgrade head`. Rolling back with `alembic downgrade base` deletes the profile table and all its records; use only on disposable development/test databases.
