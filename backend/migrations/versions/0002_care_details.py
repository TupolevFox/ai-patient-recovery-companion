"""Add user-entered diagnoses, medications, clinician instructions, and patient context."""
from alembic import op
import sqlalchemy as sa
revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

TABLES = ("diagnoses", "medications", "clinician_instructions", "patient_context")

def owned():
    return [
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("owner_subject", sa.String(255), nullable=False),
        sa.Column("provenance", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]

def upgrade():
    op.create_table("diagnoses", *owned(),
        sa.Column("condition_id", sa.String(40), nullable=False),
        sa.Column("diagnosed_on", sa.Date()),
        sa.Column("severity_or_stage", sa.String(80)),
        sa.UniqueConstraint("owner_subject", "condition_id"))
    op.create_table("medications", *owned(),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("dose", sa.String(80), nullable=False),
        sa.Column("schedule", sa.String(120), nullable=False),
        sa.Column("started_on", sa.Date()))
    op.create_table("clinician_instructions", *owned(),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("condition_id", sa.String(40)))
    op.create_table("patient_context", *owned(),
        sa.Column("age_range", sa.String(20)),
        sa.Column("sex", sa.String(20)),
        sa.Column("pregnancy", sa.String(20)),
        sa.Column("other_conditions", sa.String(300)),
        sa.Column("allergies", sa.String(300)),
        sa.UniqueConstraint("owner_subject"))
    for table in TABLES:
        op.create_index(f"ix_{table}_owner_subject", table, ["owner_subject"])

def downgrade():
    for table in reversed(TABLES):
        op.drop_table(table)
