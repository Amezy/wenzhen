"""create llm_configs and llm_usage_logs tables

Revision ID: 016
Revises: 015
"""

import os

from alembic import op
import sqlalchemy as sa

revision = "016"
down_revision = "015"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "llm_configs",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("provider", sa.String(32), nullable=False, server_default="qwen"),
        sa.Column("api_base", sa.String(512), nullable=False),
        sa.Column("api_key", sa.String(512), nullable=False),
        sa.Column("model", sa.String(128), nullable=False),
        sa.Column("vision_model", sa.String(128), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    op.create_table(
        "llm_usage_logs",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("config_id", sa.BigInteger, sa.ForeignKey("llm_configs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("session_id", sa.BigInteger, sa.ForeignKey("sessions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("model_name", sa.String(128), nullable=False),
        sa.Column("prompt_tokens", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("completion_tokens", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("total_tokens", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("request_type", sa.String(32), nullable=False, server_default="chat"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("ix_llm_usage_logs_config_id", "llm_usage_logs", ["config_id"])
    op.create_index("ix_llm_usage_logs_user_id", "llm_usage_logs", ["user_id"])
    op.create_index("ix_llm_usage_logs_created_at", "llm_usage_logs", ["created_at"])
    op.create_index("ix_llm_usage_logs_model_name", "llm_usage_logs", ["model_name"])

    # Seed default config from environment variables
    api_key = os.environ.get("LLM_API_KEY", "")
    api_base = os.environ.get("LLM_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    model = os.environ.get("LLM_MODEL", "qwen-plus")
    vision_model = os.environ.get("LLM_VISION_MODEL", "qwen-vl-plus")

    if api_key:
        op.execute(
            sa.text(
                "INSERT INTO llm_configs (name, provider, api_base, api_key, model, vision_model, is_active) "
                "VALUES (:name, :provider, :api_base, :api_key, :model, :vision_model, 1)"
            ).bindparams(
                name="通义千问 (默认)",
                provider="qwen",
                api_base=api_base,
                api_key=api_key,
                model=model,
                vision_model=vision_model,
            )
        )


def downgrade() -> None:
    op.drop_index("ix_llm_usage_logs_model_name", table_name="llm_usage_logs")
    op.drop_index("ix_llm_usage_logs_created_at", table_name="llm_usage_logs")
    op.drop_index("ix_llm_usage_logs_user_id", table_name="llm_usage_logs")
    op.drop_index("ix_llm_usage_logs_config_id", table_name="llm_usage_logs")
    op.drop_table("llm_usage_logs")
    op.drop_table("llm_configs")
