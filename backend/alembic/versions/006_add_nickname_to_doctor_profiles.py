"""add nickname column to doctor_profiles

Revision ID: 006
Revises: 005
"""

from alembic import op
import sqlalchemy as sa

revision = "006"
down_revision = "005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "doctor_profiles",
        sa.Column("nickname", sa.String(128), nullable=False, server_default=""),
    )
    # Copy existing nicknames from users table to doctor_profiles
    op.execute(
        """
        UPDATE doctor_profiles
        SET nickname = (
            SELECT users.nickname FROM users WHERE users.id = doctor_profiles.user_id
        )
        """
    )


def downgrade() -> None:
    op.drop_column("doctor_profiles", "nickname")
