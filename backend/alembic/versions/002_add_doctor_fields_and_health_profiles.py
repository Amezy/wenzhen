"""Add doctor fields to users and create health_profiles table

Revision ID: 002_add_doctor_fields
Revises: 001_initial
Create Date: 2026-03-11

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "002_add_doctor_fields"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to users table
    op.add_column("users", sa.Column("role", sa.String(16), server_default="patient", nullable=False))
    op.add_column("users", sa.Column("username", sa.String(64), nullable=True))
    op.add_column("users", sa.Column("password_hash", sa.String(256), nullable=True))
    op.add_column("users", sa.Column("phone", sa.String(20), nullable=True))

    # Make openid nullable (doctors don't have WeChat login)
    op.alter_column("users", "openid", existing_type=sa.String(64), nullable=True)

    # Add unique index on username
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    # Create health_profiles table
    op.create_table(
        "health_profiles",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("height", sa.Float(), nullable=True),
        sa.Column("weight", sa.Float(), nullable=True),
        sa.Column("bmi", sa.Float(), nullable=True),
        sa.Column("blood_type", sa.String(8), nullable=True),
        sa.Column("chronic_diseases", sa.Text(), nullable=True),
        sa.Column("allergies", sa.Text(), nullable=True),
        sa.Column("current_medications", sa.Text(), nullable=True),
        sa.Column("medical_history", sa.Text(), nullable=True),
        sa.Column("recent_reports", sa.Text(), nullable=True),
        sa.Column("diet_habits", sa.Text(), nullable=True),
        sa.Column("exercise_frequency", sa.String(32), nullable=True),
        sa.Column("sleep_quality", sa.String(32), nullable=True),
        sa.Column("smoking", sa.Boolean(), nullable=True),
        sa.Column("drinking", sa.Boolean(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_health_profiles_user_id", "health_profiles", ["user_id"], unique=True)


def downgrade() -> None:
    op.drop_table("health_profiles")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_column("users", "phone")
    op.drop_column("users", "password_hash")
    op.drop_column("users", "username")
    op.drop_column("users", "role")
    op.alter_column("users", "openid", existing_type=sa.String(64), nullable=False)
