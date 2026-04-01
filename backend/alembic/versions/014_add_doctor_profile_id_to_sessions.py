"""add doctor_profile_id to sessions

Revision ID: 014
Revises: 013
"""

from alembic import op
import sqlalchemy as sa

revision = "014"
down_revision = "013"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "sessions",
        sa.Column("doctor_profile_id", sa.BigInteger, nullable=True),
    )
    op.create_index("ix_sessions_doctor_profile_id", "sessions", ["doctor_profile_id"])

    # Backfill: set doctor_profile_id from doctor_id (user_id) for existing sessions
    conn = op.get_bind()
    conn.execute(sa.text("""
        UPDATE sessions s
        JOIN doctor_profiles dp ON dp.user_id = s.doctor_id
        SET s.doctor_profile_id = dp.id
        WHERE s.doctor_id IS NOT NULL AND s.session_type = 'doctor'
    """))


def downgrade() -> None:
    op.drop_index("ix_sessions_doctor_profile_id", table_name="sessions")
    op.drop_column("sessions", "doctor_profile_id")
