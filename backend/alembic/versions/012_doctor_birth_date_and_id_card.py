"""replace age with birth_date, add id_card to doctor_profiles

Revision ID: 012
Revises: 011
"""

from alembic import op
import sqlalchemy as sa

revision = "012"
down_revision = "011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("doctor_profiles", "age")
    op.add_column("doctor_profiles", sa.Column("birth_date", sa.Date(), nullable=True))
    op.add_column("doctor_profiles", sa.Column("id_card", sa.String(18), nullable=True))


def downgrade() -> None:
    op.drop_column("doctor_profiles", "id_card")
    op.drop_column("doctor_profiles", "birth_date")
    op.add_column("doctor_profiles", sa.Column("age", sa.Integer(), nullable=True))
