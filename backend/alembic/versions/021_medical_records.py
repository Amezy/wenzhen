"""create medical_records (门诊病历)

Revision ID: 021
Revises: 020
"""

from alembic import op
import sqlalchemy as sa

revision = "021"
down_revision = "020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "medical_records",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("tenant", sa.String(32), nullable=False, server_default="zhiyikang"),
        sa.Column("patient_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("doctor_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("patient_name", sa.String(64), nullable=True),
        sa.Column("patient_gender", sa.String(8), nullable=True),
        sa.Column("patient_age", sa.String(16), nullable=True),
        sa.Column("card_no", sa.String(32), nullable=True),
        sa.Column("department", sa.String(64), nullable=True),
        sa.Column("visit_date", sa.Date, nullable=True),
        sa.Column("chief_complaint", sa.Text, nullable=True),
        sa.Column("present_illness", sa.Text, nullable=True),
        sa.Column("past_history", sa.Text, nullable=True),
        sa.Column("examination", sa.Text, nullable=True),
        sa.Column("diagnosis", sa.Text, nullable=True),
        sa.Column("treatment_plan", sa.Text, nullable=True),
        sa.Column("disposal", sa.Text, nullable=True),
        sa.Column("advice", sa.Text, nullable=True),
        sa.Column("doctor_signature", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index("ix_medical_records_tenant", "medical_records", ["tenant"])
    op.create_index("ix_medical_records_patient_id", "medical_records", ["patient_id"])
    op.create_index("ix_medical_records_doctor_id", "medical_records", ["doctor_id"])


def downgrade() -> None:
    op.drop_index("ix_medical_records_doctor_id", table_name="medical_records")
    op.drop_index("ix_medical_records_patient_id", table_name="medical_records")
    op.drop_index("ix_medical_records_tenant", table_name="medical_records")
    op.drop_table("medical_records")
