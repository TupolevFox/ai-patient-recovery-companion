"""Add recovery plans and their task checks."""
from alembic import op
import sqlalchemy as sa
revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

def owned():
    return [
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("owner_subject", sa.String(255), nullable=False),
        sa.Column("provenance", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]

def upgrade():
    op.create_table("recovery_plans", *owned(),
        sa.Column("condition_id", sa.String(40), nullable=False),
        sa.Column("started_on", sa.Date(), nullable=False),
        sa.Column("current_stage", sa.Integer(), nullable=False),
        sa.UniqueConstraint("owner_subject", "condition_id"))
    op.create_index("ix_recovery_plans_owner_subject", "recovery_plans", ["owner_subject"])
    op.create_table("task_checks", *owned(),
        sa.Column("plan_id", sa.String(36), sa.ForeignKey("recovery_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("task_key", sa.String(80), nullable=False),
        sa.Column("done_on", sa.Date(), nullable=False),
        sa.UniqueConstraint("plan_id", "task_key", "done_on"))
    op.create_index("ix_task_checks_owner_subject", "task_checks", ["owner_subject"])
    op.create_index("ix_task_checks_plan_id", "task_checks", ["plan_id"])

def downgrade():
    op.drop_table("task_checks")
    op.drop_table("recovery_plans")
