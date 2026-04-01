"""revert doctor role: doctors stay as patient in users table

Revision ID: 010
Revises: 009
"""

from alembic import op

revision = "010"
down_revision = "009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE users SET role='patient' WHERE role='doctor'")


def downgrade() -> None:
    op.execute(
        "UPDATE users SET role='doctor' "
        "WHERE role='patient' AND id IN "
        "(SELECT user_id FROM doctor_profiles WHERE user_id IS NOT NULL AND is_active = 1)"
    )
