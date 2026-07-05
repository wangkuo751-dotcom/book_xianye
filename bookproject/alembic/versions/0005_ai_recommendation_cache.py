"""add ai recommendation cache

Revision ID: 0005_ai_recommendation_cache
Revises: 0004_reader_model
Create Date: 2026-07-04 12:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0005_ai_recommendation_cache"
down_revision = "0004_reader_model"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "t_ai_recommendation_cache",
        sa.Column("cacheId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), nullable=False),
        sa.Column("cacheKey", sa.CHAR(length=64), nullable=False, unique=True),
        sa.Column("profileHash", sa.CHAR(length=64), nullable=False),
        sa.Column("query", sa.String(length=500), nullable=False),
        sa.Column("resultJson", sa.String(length=10000), nullable=False),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
        sa.ForeignKeyConstraint(["uid"], ["t_user.uid"]),
    )


def downgrade() -> None:
    op.drop_table("t_ai_recommendation_cache")
