"""Add gender field to health_profiles table

Revision ID: 003_add_gender
Revises: 002_add_doctor_fields
Create Date: 2026-03-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "003_add_gender"
down_revision: Union[str, None] = "002_add_doctor_fields"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("health_profiles", sa.Column("gender", sa.String(8), nullable=True))


def downgrade() -> None:
    op.drop_column("health_profiles", "gender")
