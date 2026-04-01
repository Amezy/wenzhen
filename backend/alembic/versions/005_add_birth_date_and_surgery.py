"""add birth_date and surgery_history to health_profiles

Revision ID: 005
Revises: 004_three_portal
"""

from alembic import op
import sqlalchemy as sa

revision = "005"
down_revision = "004_three_portal"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("health_profiles", sa.Column("birth_date", sa.Date(), nullable=True))
    op.add_column("health_profiles", sa.Column("surgery_history", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("health_profiles", "surgery_history")
    op.drop_column("health_profiles", "birth_date")
