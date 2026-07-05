"""add test only reading content

Revision ID: 0002_test_only_reading_content
Revises: 0001_initial_schema
Create Date: 2026-07-04 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_test_only_reading_content"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("t_book", sa.Column("contentSource", sa.String(length=50), nullable=False, server_default="manual"))
    op.add_column("t_book", sa.Column("copyrightStatus", sa.String(length=50), nullable=False, server_default="test_only"))
    op.add_column("t_book", sa.Column("licenseName", sa.String(length=100), nullable=False, server_default=""))
    op.add_column("t_book", sa.Column("licenseUrl", sa.String(length=500), nullable=False, server_default=""))
    op.add_column("t_book", sa.Column("sourceUrl", sa.String(length=500), nullable=False, server_default=""))
    op.add_column("t_book", sa.Column("canReadFullText", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_table(
        "t_book_chapter",
        sa.Column("chapterId", sa.CHAR(length=32), primary_key=True),
        sa.Column("bid", sa.CHAR(length=32), sa.ForeignKey("t_book.bid"), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("content", sa.String(length=10000), nullable=False),
        sa.Column("wordCount", sa.Integer(), nullable=False),
        sa.Column("sourceUrl", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("orderBy", sa.Integer(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("t_book_chapter")
    op.drop_column("t_book", "canReadFullText")
    op.drop_column("t_book", "sourceUrl")
    op.drop_column("t_book", "licenseUrl")
    op.drop_column("t_book", "licenseName")
    op.drop_column("t_book", "copyrightStatus")
    op.drop_column("t_book", "contentSource")
