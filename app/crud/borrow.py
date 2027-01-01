from datetime import datetime, timedelta, timezone
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.borrow import Borrow
from app.models.book import Book
from app.models.user import User
from app.core.config import settings
from fastapi import HTTPException, status


ACTIVE_BORROW_INDEX = "uq_borrows_active_book"


def _is_active_borrow_conflict(error: IntegrityError) -> bool:
    constraint_name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
    if constraint_name == ACTIVE_BORROW_INDEX:
        return True

    message = str(error.orig).lower()
    return "unique constraint failed: borrows.book_id" in message


def borrow_book(db: Session, user_id: int, book: Book):
    try:
        user = (
            db.query(User)
            .filter(User.id == user_id)
            .with_for_update()
            .first()
        )
        if user is None or not user.is_active:
            db.rollback()
            raise HTTPException(status_code=401, detail="Could not validate credentials")

        active_count = (
            db.query(Borrow.id)
            .filter(Borrow.user_id == user_id, Borrow.returned_at.is_(None))
            .count()
        )
        if active_count >= settings.MAX_ACTIVE_LOANS_PER_USER:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Active loan limit reached",
            )

        now = datetime.now(timezone.utc)
        claimed = db.execute(
            update(Book)
            .where(Book.id == book.id, Book.is_available.is_(True))
            .values(is_available=False)
            .execution_options(synchronize_session=False)
        )
        if claimed.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Book is not available"
            )

        borrow = Borrow(
            user_id=user_id,
            book_id=book.id,
            borrowed_at=now,
            due_date=now + timedelta(days=settings.DEFAULT_LOAN_DAYS),
        )
        db.add(borrow)
        db.commit()
        db.refresh(borrow)
        return borrow
    except IntegrityError as error:
        db.rollback()
        if _is_active_borrow_conflict(error):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Book is not available"
            ) from error
        raise
    except Exception:
        db.rollback()
        raise


def return_book(db: Session, user_id: int, book: Book):
    borrow = (
        db.query(Borrow)
        .filter(
            Borrow.book_id == book.id,
            Borrow.user_id == user_id,
            Borrow.returned_at.is_(None)
        )
        .first()
    )

    if not borrow:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have not borrowed this book"
        )

    try:
        returned_at = datetime.now(timezone.utc)
        closed = db.execute(
            update(Borrow)
            .where(Borrow.id == borrow.id, Borrow.returned_at.is_(None))
            .values(returned_at=returned_at)
            .execution_options(synchronize_session=False)
        )
        if closed.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have not borrowed this book"
            )

        db.execute(
            update(Book)
            .where(Book.id == book.id)
            .values(is_available=True)
            .execution_options(synchronize_session=False)
        )
        db.commit()
        db.refresh(borrow)
        return borrow
    except Exception:
        db.rollback()
        raise


def renew_book(db: Session, user_id: int, book: Book):
    borrow = (
        db.query(Borrow)
        .filter(
            Borrow.book_id == book.id,
            Borrow.user_id == user_id,
            Borrow.returned_at.is_(None),
        )
        .first()
    )
    if borrow is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have not borrowed this book",
        )
    if borrow.renewal_count >= 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Loan has already been renewed",
        )

    due_date = borrow.due_date
    now = datetime.now(timezone.utc)
    if due_date.tzinfo is None:
        due_date = due_date.replace(tzinfo=timezone.utc)
    renewed_due_date = max(due_date, now) + timedelta(days=settings.DEFAULT_LOAN_DAYS)
    try:
        result = db.execute(
            update(Borrow)
            .where(
                Borrow.id == borrow.id,
                Borrow.returned_at.is_(None),
                Borrow.renewal_count == 0,
            )
            .values(due_date=renewed_due_date, renewal_count=1)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Loan has already been renewed or returned",
            )
        db.commit()
        db.refresh(borrow)
        return borrow
    except Exception:
        db.rollback()
        raise
