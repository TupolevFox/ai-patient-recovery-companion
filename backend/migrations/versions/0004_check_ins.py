"""Add daily symptom check-ins for recovery plans."""
from alembic import op
import sqlalchemy as sa
revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("check_ins",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("owner_subject", sa.String(255), nullable=False),
        sa.Column("provenance", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("plan_id", sa.String(36), sa.ForeignKey("recovery_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("feeling", sa.Integer(), nullable=False),
        sa.Column("compared", sa.String(10)),
        sa.Column("symptoms", sa.JSON(), nullable=False),
        sa.Column("warning_signs", sa.JSON(), nullable=False),
        sa.Column("note", sa.Text()),
        sa.UniqueConstraint("plan_id", "day"))
    op.create_index("ix_check_ins_owner_subject", "check_ins", ["owner_subject"])
    op.create_index("ix_check_ins_plan_id", "check_ins", ["plan_id"])

def downgrade():
    op.drop_table("check_ins")
