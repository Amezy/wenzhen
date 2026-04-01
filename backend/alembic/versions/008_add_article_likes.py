"""add article_likes table and like_count column

Revision ID: 008
Revises: 007
"""

from alembic import op
import sqlalchemy as sa

revision = "008"
down_revision = "007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("articles", sa.Column("like_count", sa.Integer, nullable=False, server_default="0"))

    op.create_table(
        "article_likes",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("article_id", sa.BigInteger, sa.ForeignKey("articles.id"), nullable=False),
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("article_id", "user_id", name="uq_article_likes_article_user"),
    )


def downgrade() -> None:
    op.drop_table("article_likes")
    op.drop_column("articles", "like_count")
