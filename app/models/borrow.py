from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, text
from datetime import datetime, timezone

from sqlalchemy.sql import func
from app.db.base import Base


class Borrow(Base):
    __tablename__ = "borrows"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)

    borrowed_at = Column(DateTime(timezone=True), server_default=func.now())
    due_date = Column(DateTime(timezone=True), nullable=False)
    returned_at = Column(DateTime(timezone=True), nullable=True)
    renewal_count = Column(Integer, nullable=False, server_default=text("0"))

    __table_args__ = (
        Index(
            "uq_borrows_active_book",
            "book_id",
            unique=True,
            postgresql_where=text("returned_at IS NULL"),
            sqlite_where=text("returned_at IS NULL"),
        ),
    )

    @property
    def is_overdue(self):
        if self.returned_at is not None or self.due_date is None:
            return False
        due_date = self.due_date
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)
        return due_date < datetime.now(timezone.utc)
