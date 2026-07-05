"""add reader model

Revision ID: 0004_reader_model
Revises: 0003_email_verification_codes
Create Date: 2026-07-04 11:30:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0004_reader_model"
down_revision = "0003_email_verification_codes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("t_reading_progress") as batch_op:
        batch_op.add_column(sa.Column("chapterId", sa.CHAR(length=32), nullable=True))
        batch_op.add_column(sa.Column("paragraphIndex", sa.Integer(), nullable=False, server_default="0"))
        batch_op.create_foreign_key("fk_reading_progress_chapter", "t_book_chapter", ["chapterId"], ["chapterId"])

    op.create_table(
        "t_reading_bookmark",
        sa.Column("bookmarkId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), nullable=False),
        sa.Column("chapterId", sa.CHAR(length=32), nullable=False),
        sa.Column("paragraphIndex", sa.Integer(), nullable=False),
        sa.Column("note", sa.String(length=500), nullable=False),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
        sa.ForeignKeyConstraint(["uid"], ["t_user.uid"]),
        sa.ForeignKeyConstraint(["bid"], ["t_book.bid"]),
        sa.ForeignKeyConstraint(["chapterId"], ["t_book_chapter.chapterId"]),
    )
    op.create_table(
        "t_reading_note",
        sa.Column("noteId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), nullable=False),
        sa.Column("chapterId", sa.CHAR(length=32), nullable=False),
        sa.Column("paragraphIndex", sa.Integer(), nullable=False),
        sa.Column("selectedText", sa.String(length=1000), nullable=False),
        sa.Column("note", sa.String(length=2000), nullable=False),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
        sa.Column("updatedAt", sa.CHAR(length=19), nullable=False),
        sa.ForeignKeyConstraint(["uid"], ["t_user.uid"]),
        sa.ForeignKeyConstraint(["bid"], ["t_book.bid"]),
        sa.ForeignKeyConstraint(["chapterId"], ["t_book_chapter.chapterId"]),
    )
    op.create_table(
        "t_reading_highlight",
        sa.Column("highlightId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), nullable=False),
        sa.Column("chapterId", sa.CHAR(length=32), nullable=False),
        sa.Column("paragraphIndex", sa.Integer(), nullable=False),
        sa.Column("selectedText", sa.String(length=1000), nullable=False),
        sa.Column("color", sa.String(length=30), nullable=False),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
        sa.ForeignKeyConstraint(["uid"], ["t_user.uid"]),
        sa.ForeignKeyConstraint(["bid"], ["t_book.bid"]),
        sa.ForeignKeyConstraint(["chapterId"], ["t_book_chapter.chapterId"]),
    )


def downgrade() -> None:
    op.drop_table("t_reading_highlight")
    op.drop_table("t_reading_note")
    op.drop_table("t_reading_bookmark")
    with op.batch_alter_table("t_reading_progress") as batch_op:
        batch_op.drop_constraint("fk_reading_progress_chapter", type_="foreignkey")
        batch_op.drop_column("paragraphIndex")
        batch_op.drop_column("chapterId")
