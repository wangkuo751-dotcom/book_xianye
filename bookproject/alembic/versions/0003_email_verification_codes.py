"""add email verification codes

Revision ID: 0003_email_verification_codes
Revises: 0002_test_only_reading_content
Create Date: 2026-07-04 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0003_email_verification_codes"
down_revision = "0002_test_only_reading_content"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "t_email_verification_code",
        sa.Column("codeId", sa.CHAR(length=32), primary_key=True),
        sa.Column("email", sa.String(length=100), nullable=False),
        sa.Column("codeHash", sa.String(length=255), nullable=False),
        sa.Column("purpose", sa.String(length=20), nullable=False),
        sa.Column("expiresAt", sa.CHAR(length=19), nullable=False),
        sa.Column("used", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("t_email_verification_code")
