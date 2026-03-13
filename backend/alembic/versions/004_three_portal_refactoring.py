"""Three portal refactoring: doctor_profiles table, session fields, role migration

Revision ID: 004_three_portal
Revises: 003_add_gender
Create Date: 2026-03-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "004_three_portal"
down_revision: Union[str, None] = "003_add_gender"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create doctor_profiles table
    op.create_table(
        "doctor_profiles",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(64), nullable=True),
        sa.Column("specialty", sa.String(256), nullable=True),
        sa.Column("hospital", sa.String(128), nullable=True),
        sa.Column("department", sa.String(128), nullable=True),
        sa.Column("introduction", sa.Text(), nullable=True),
        sa.Column("avatar_url", sa.String(512), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("1"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    # Add session_type and doctor_id to sessions
    op.add_column("sessions", sa.Column("session_type", sa.String(16), server_default="ai", nullable=False))
    op.add_column("sessions", sa.Column("doctor_id", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=True))

    # Add is_super_admin column to users
    op.add_column("users", sa.Column("is_super_admin", sa.Boolean(), server_default=sa.text("0"), nullable=False))

    # Migrate existing doctor accounts to admin role
    op.execute("UPDATE users SET role = 'admin' WHERE role = 'doctor'")

    # Seed default super admin account (password: admin123)
    # Use INSERT IGNORE to skip if 'admin' username already exists
    op.execute(
        "INSERT IGNORE INTO users (nickname, role, username, password_hash, is_super_admin, created_at, updated_at) "
        "VALUES ('超级管理员', 'admin', 'admin', "
        "'$2b$12$tnJDq0wZdTnSGGTkK5QnW.VrkTuigVpTk7/Yv9NQecjBsvbfjgc1e', "
        "1, NOW(), NOW())"
    )
    # Ensure existing admin user has correct role and super admin flag
    op.execute("UPDATE users SET role = 'admin', is_super_admin = 1 WHERE username = 'admin'")


def downgrade() -> None:
    # Remove seeded super admin
    op.execute("DELETE FROM users WHERE username = 'admin' AND is_super_admin = 1")

    # Revert admin role back to doctor
    op.execute("UPDATE users SET role = 'doctor' WHERE role = 'admin'")

    # Remove is_super_admin column
    op.drop_column("users", "is_super_admin")

    # Remove session columns
    op.drop_column("sessions", "doctor_id")
    op.drop_column("sessions", "session_type")

    # Drop doctor_profiles table
    op.drop_table("doctor_profiles")
