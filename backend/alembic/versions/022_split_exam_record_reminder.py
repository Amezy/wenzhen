"""split: exam_records (检查结果) 独立于 exam_reminders (复诊提醒)

Revision ID: 022
Revises: 021

exam_reminders 退回纯复诊提醒：移除 template_id/form_data/attachments。
新建 exam_records 承载检查结果（检查项目+表单数据+拍照存档，无提醒时间）。
exam_reminders 表此前无真实数据，直接改列安全。
"""

from alembic import op
import sqlalchemy as sa

revision = "022"
down_revision = "021"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1) exam_reminders 移除检查相关列（退回纯提醒）
    for col in ("template_id", "form_data", "attachments"):
        try:
            op.drop_column("exam_reminders", col)
        except Exception:
            pass
    try:
        op.drop_index("ix_exam_reminders_template_id", table_name="exam_reminders")
    except Exception:
        pass

    # 2) 新建 exam_records（检查结果）
    op.create_table(
        "exam_records",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("tenant", sa.String(32), nullable=False, server_default="zhiyikang"),
        sa.Column("patient_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("doctor_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("exam_name", sa.String(128), nullable=False),
        sa.Column("exam_date", sa.Date, nullable=True),
        sa.Column("result_summary", sa.Text, nullable=True),
        sa.Column("template_id", sa.BigInteger, nullable=True),
        sa.Column("form_data", sa.Text, nullable=True),
        sa.Column("attachments", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index("ix_exam_records_tenant", "exam_records", ["tenant"])
    op.create_index("ix_exam_records_patient_id", "exam_records", ["patient_id"])
    op.create_index("ix_exam_records_doctor_id", "exam_records", ["doctor_id"])
    op.create_index("ix_exam_records_template_id", "exam_records", ["template_id"])


def downgrade() -> None:
    op.drop_index("ix_exam_records_template_id", table_name="exam_records")
    op.drop_index("ix_exam_records_doctor_id", table_name="exam_records")
    op.drop_index("ix_exam_records_patient_id", table_name="exam_records")
    op.drop_index("ix_exam_records_tenant", table_name="exam_records")
    op.drop_table("exam_records")
    op.add_column("exam_reminders", sa.Column("template_id", sa.BigInteger, nullable=True))
    op.add_column("exam_reminders", sa.Column("form_data", sa.Text, nullable=True))
    op.add_column("exam_reminders", sa.Column("attachments", sa.Text, nullable=True))
