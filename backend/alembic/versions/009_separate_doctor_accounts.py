"""separate doctor accounts: add phone to doctor_profiles, make user_id nullable

Revision ID: 009
Revises: 008
"""

from alembic import op
import sqlalchemy as sa

revision = "009"
down_revision = "008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add phone column to doctor_profiles
    op.add_column("doctor_profiles", sa.Column("phone", sa.String(20), nullable=True))
    op.create_index("ix_doctor_profiles_phone", "doctor_profiles", ["phone"], unique=True)

    # Make user_id nullable
    op.alter_column(
        "doctor_profiles",
        "user_id",
        existing_type=sa.BigInteger(),
        nullable=True,
    )

    # Update existing doctor users: set role='doctor' where they have active profiles
    op.execute(
        "UPDATE users SET role='doctor' "
        "WHERE id IN (SELECT user_id FROM doctor_profiles WHERE user_id IS NOT NULL AND is_active = 1)"
    )


def downgrade() -> None:
    # Revert user roles
    op.execute(
        "UPDATE users SET role='patient' "
        "WHERE role='doctor' AND id IN (SELECT user_id FROM doctor_profiles WHERE user_id IS NOT NULL)"
    )

    # Make user_id non-nullable again
    op.alter_column(
        "doctor_profiles",
        "user_id",
        existing_type=sa.BigInteger(),
        nullable=False,
    )

    # Remove phone column and index
    op.drop_index("ix_doctor_profiles_phone", table_name="doctor_profiles")
    op.drop_column("doctor_profiles", "phone")
