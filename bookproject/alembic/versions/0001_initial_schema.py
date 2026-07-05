"""initial bookstore schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-04 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "t_user",
        sa.Column("uid", sa.CHAR(length=32), primary_key=True),
        sa.Column("loginname", sa.String(length=50), nullable=False),
        sa.Column("loginpass", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=50), nullable=False),
        sa.Column("status", sa.Boolean(), nullable=False),
        sa.Column("activationCode", sa.CHAR(length=64), nullable=False),
        sa.UniqueConstraint("loginname"),
    )
    op.create_table(
        "t_category",
        sa.Column("cid", sa.CHAR(length=32), primary_key=True),
        sa.Column("cname", sa.String(length=50), nullable=False),
        sa.Column("pid", sa.CHAR(length=32), sa.ForeignKey("t_category.cid"), nullable=True),
        sa.Column("desc", sa.String(length=100), nullable=False),
        sa.Column("orderBy", sa.Integer(), nullable=False),
    )
    op.create_table(
        "t_admin",
        sa.Column("adminId", sa.CHAR(length=32), primary_key=True),
        sa.Column("adminname", sa.String(length=50), nullable=False),
        sa.Column("adminpwd", sa.String(length=50), nullable=False),
        sa.UniqueConstraint("adminname"),
    )
    op.create_table(
        "t_book",
        sa.Column("bid", sa.CHAR(length=32), primary_key=True),
        sa.Column("bname", sa.String(length=200), nullable=False),
        sa.Column("author", sa.String(length=50), nullable=False),
        sa.Column("price", sa.Numeric(8, 2), nullable=False),
        sa.Column("currPrice", sa.Numeric(8, 2), nullable=False),
        sa.Column("discount", sa.Numeric(3, 1), nullable=False),
        sa.Column("press", sa.String(length=100), nullable=False),
        sa.Column("edition", sa.Integer(), nullable=False),
        sa.Column("pageNum", sa.Integer(), nullable=False),
        sa.Column("wordNum", sa.Integer(), nullable=False),
        sa.Column("printtime", sa.CHAR(length=10), nullable=False),
        sa.Column("booksize", sa.Integer(), nullable=False),
        sa.Column("paper", sa.String(length=50), nullable=False),
        sa.Column("cid", sa.CHAR(length=32), sa.ForeignKey("t_category.cid"), nullable=False),
        sa.Column("image_w", sa.String(length=100), nullable=False),
        sa.Column("image_b", sa.String(length=100), nullable=False),
        sa.Column("isFree", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("previewTitle", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("previewContent", sa.String(length=2000), nullable=False, server_default=""),
        sa.Column("orderBy", sa.Integer(), nullable=False),
    )
    op.create_table(
        "t_cartitem",
        sa.Column("cartItemId", sa.CHAR(length=32), primary_key=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), sa.ForeignKey("t_book.bid"), nullable=False),
        sa.Column("uid", sa.CHAR(length=32), sa.ForeignKey("t_user.uid"), nullable=False),
        sa.Column("orderBy", sa.Integer(), nullable=False),
    )
    op.create_table(
        "t_order",
        sa.Column("oid", sa.CHAR(length=32), primary_key=True),
        sa.Column("ordertime", sa.CHAR(length=19), nullable=False),
        sa.Column("total", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", sa.Integer(), nullable=False),
        sa.Column("address", sa.String(length=1000), nullable=False),
        sa.Column("uid", sa.CHAR(length=32), sa.ForeignKey("t_user.uid"), nullable=False),
    )
    op.create_table(
        "t_orderitem",
        sa.Column("orderItemId", sa.CHAR(length=32), primary_key=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("subtotal", sa.Numeric(8, 2), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), sa.ForeignKey("t_book.bid"), nullable=False),
        sa.Column("bname", sa.String(length=200), nullable=False),
        sa.Column("currPrice", sa.Numeric(8, 2), nullable=False),
        sa.Column("image_b", sa.String(length=100), nullable=False),
        sa.Column("oid", sa.CHAR(length=32), sa.ForeignKey("t_order.oid"), nullable=False),
    )
    op.create_table(
        "t_reading_preference",
        sa.Column("uid", sa.CHAR(length=32), sa.ForeignKey("t_user.uid"), primary_key=True),
        sa.Column("topics", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("moods", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("goal", sa.String(length=500), nullable=False, server_default=""),
    )
    op.create_table(
        "t_reading_favorite",
        sa.Column("favoriteId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), sa.ForeignKey("t_user.uid"), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), sa.ForeignKey("t_book.bid"), nullable=False),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
    )
    op.create_table(
        "t_reading_history",
        sa.Column("historyId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), sa.ForeignKey("t_user.uid"), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), sa.ForeignKey("t_book.bid"), nullable=False),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("progressPercent", sa.Integer(), nullable=False),
        sa.Column("createdAt", sa.CHAR(length=19), nullable=False),
    )
    op.create_table(
        "t_reading_progress",
        sa.Column("progressId", sa.CHAR(length=32), primary_key=True),
        sa.Column("uid", sa.CHAR(length=32), sa.ForeignKey("t_user.uid"), nullable=False),
        sa.Column("bid", sa.CHAR(length=32), sa.ForeignKey("t_book.bid"), nullable=False),
        sa.Column("progressPercent", sa.Integer(), nullable=False),
        sa.Column("updatedAt", sa.CHAR(length=19), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("t_reading_progress")
    op.drop_table("t_reading_history")
    op.drop_table("t_reading_favorite")
    op.drop_table("t_reading_preference")
    op.drop_table("t_orderitem")
    op.drop_table("t_order")
    op.drop_table("t_cartitem")
    op.drop_table("t_book")
    op.drop_table("t_admin")
    op.drop_table("t_category")
    op.drop_table("t_user")
