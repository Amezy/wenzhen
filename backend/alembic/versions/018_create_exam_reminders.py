"""create exam_reminders table

Revision ID: 018
Revises: 017
"""

from alembic import op
import sqlalchemy as sa

revision = "018"
down_revision = "017"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "exam_reminders",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("tenant", sa.String(32), nullable=False, server_default="zhiyikang"),
        sa.Column("patient_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("doctor_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("exam_name", sa.String(128), nullable=False),
        sa.Column("exam_info", sa.Text, nullable=True),
        sa.Column("remind_at", sa.DateTime, nullable=False),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index("ix_exam_reminders_tenant", "exam_reminders", ["tenant"])
    op.create_index("ix_exam_reminders_patient_id", "exam_reminders", ["patient_id"])
    op.create_index("ix_exam_reminders_doctor_id", "exam_reminders", ["doctor_id"])
    op.create_index("ix_exam_reminders_remind_at", "exam_reminders", ["remind_at"])


def downgrade() -> None:
    op.drop_index("ix_exam_reminders_remind_at", table_name="exam_reminders")
    op.drop_index("ix_exam_reminders_doctor_id", table_name="exam_reminders")
    op.drop_index("ix_exam_reminders_patient_id", table_name="exam_reminders")
    op.drop_index("ix_exam_reminders_tenant", table_name="exam_reminders")
    op.drop_table("exam_reminders")
