"""add tenants table and tenant column to business tables (multi-tenant)

Revision ID: 017
Revises: 016
"""

from alembic import op
import sqlalchemy as sa

revision = "017"
down_revision = "016"
branch_labels = None
depends_on = None

# 需要租户隔离的业务表
TENANT_TABLES = [
    "users",
    "sessions",
    "messages",
    "health_profiles",
    "doctor_profiles",
    "articles",
    "article_likes",
    "suggested_questions",
    "feedbacks",
    "llm_configs",
    "llm_usage_logs",
]

# 初始租户
SEED_TENANTS = [
    ("zhiyikang", "智益康"),
    ("xiaoyeruchu", "笑靥如初"),
]


def upgrade() -> None:
    # 1) 租户注册表
    op.create_table(
        "tenants",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(32), nullable=False),
        sa.Column("name", sa.String(128), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("1")),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index("ix_tenants_code", "tenants", ["code"], unique=True)

    # 2) 初始化租户
    for code, name in SEED_TENANTS:
        op.execute(
            sa.text(
                "INSERT INTO tenants (code, name, is_active) VALUES (:code, :name, 1)"
            ).bindparams(code=code, name=name)
        )

    # 3) 各业务表加 tenant 列（server_default 自动把存量行回填为 zhiyikang）+ 索引
    for table in TENANT_TABLES:
        op.add_column(
            table,
            sa.Column("tenant", sa.String(32), nullable=False, server_default="zhiyikang"),
        )
        op.create_index(f"ix_{table}_tenant", table, ["tenant"])


def downgrade() -> None:
    for table in TENANT_TABLES:
        op.drop_index(f"ix_{table}_tenant", table_name=table)
        op.drop_column(table, "tenant")
    op.drop_index("ix_tenants_code", table_name="tenants")
    op.drop_table("tenants")
