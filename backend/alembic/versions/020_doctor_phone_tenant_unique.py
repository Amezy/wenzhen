"""doctor_profiles: phone 唯一约束改为 (tenant, phone) 复合唯一

Revision ID: 020
Revises: 019

多租户下同一手机号可存在于不同租户，原 phone 全局唯一约束需改为按租户唯一。
"""

from alembic import op

revision = "020"
down_revision = "019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 幂等处理：老库索引名可能不同，忽略删除失败
    try:
        op.drop_index("ix_doctor_profiles_phone", table_name="doctor_profiles")
    except Exception:
        pass
    try:
        op.create_index(
            "ix_doctor_profiles_tenant_phone",
            "doctor_profiles",
            ["tenant", "phone"],
            unique=True,
        )
    except Exception:
        # dev 已手动创建，重复创建会报错，忽略
        pass


def downgrade() -> None:
    try:
        op.drop_index("ix_doctor_profiles_tenant_phone", table_name="doctor_profiles")
    except Exception:
        pass
    op.create_index("ix_doctor_profiles_phone", "doctor_profiles", ["phone"], unique=True)
