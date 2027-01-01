"""ensure one active borrow per book

Revision ID: e3c2a4917b6d
Revises: d7a1f2c3b4e5
Create Date: 2027-01-01
"""

from alembic import op
import sqlalchemy as sa


revision = "e3c2a4917b6d"
down_revision = "d7a1f2c3b4e5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    duplicate = op.get_bind().execute(
        sa.text(
            "SELECT book_id, COUNT(*) AS active_count "
            "FROM borrows WHERE returned_at IS NULL "
            "GROUP BY book_id HAVING COUNT(*) > 1 LIMIT 1"
        )
    ).first()
    if duplicate:
        raise RuntimeError(
            "Cannot create uq_borrows_active_book: duplicate active loans exist "
            f"for book_id {duplicate.book_id} ({duplicate.active_count} rows). "
            "Resolve the duplicate active loans before retrying this migration."
        )

    op.create_index(
        "uq_borrows_active_book",
        "borrows",
        ["book_id"],
        unique=True,
        postgresql_where=sa.text("returned_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_borrows_active_book", table_name="borrows")
