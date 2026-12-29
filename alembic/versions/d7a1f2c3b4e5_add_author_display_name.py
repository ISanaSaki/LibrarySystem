"""add nullable author display name

Revision ID: d7a1f2c3b4e5
Revises: b455d57012ce
Create Date: 2026-12-29
"""

from alembic import op
import sqlalchemy as sa

revision = "d7a1f2c3b4e5"
down_revision = "b455d57012ce"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("authors", sa.Column("display_name", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("authors", "display_name")
