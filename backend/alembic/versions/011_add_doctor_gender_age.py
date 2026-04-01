"""add gender and age to doctor_profiles

Revision ID: 011
Revises: 010
"""

from alembic import op
import sqlalchemy as sa

revision = "011"
down_revision = "010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("doctor_profiles", sa.Column("gender", sa.String(10), nullable=True))
    op.add_column("doctor_profiles", sa.Column("age", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("doctor_profiles", "age")
    op.drop_column("doctor_profiles", "gender")
