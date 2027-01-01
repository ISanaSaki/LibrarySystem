"""add user profile fields

Revision ID: f6a4c8d1e2b3
Revises: e3c2a4917b6d
Create Date: 2027-01-01
"""

from alembic import op
import sqlalchemy as sa


revision = "f6a4c8d1e2b3"
down_revision = "e3c2a4917b6d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("full_name", sa.String(), nullable=True))
    op.add_column("users", sa.Column("phone", sa.String(), nullable=True))
    op.add_column(
        "users",
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "created_at")
    op.drop_column("users", "phone")
    op.drop_column("users", "full_name")
