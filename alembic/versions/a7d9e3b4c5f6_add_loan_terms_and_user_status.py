"""add loan terms and user status

Revision ID: a7d9e3b4c5f6
Revises: f6a4c8d1e2b3
Create Date: 2027-01-01
"""

from alembic import op
import sqlalchemy as sa


revision = "a7d9e3b4c5f6"
down_revision = "f6a4c8d1e2b3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "borrows",
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
    )
    op.execute("UPDATE borrows SET due_date = COALESCE(borrowed_at, now()) + INTERVAL '14 days'")
    op.alter_column("borrows", "due_date", nullable=False)
    op.add_column(
        "borrows",
        sa.Column("renewal_count", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "users",
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "is_active")
    op.drop_column("borrows", "renewal_count")
    op.drop_column("borrows", "due_date")
