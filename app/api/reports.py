from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.session import get_db
from app.models import Book, Borrow
from app.api.deps import get_current_user
from app.models.user import User
from app.models.author import Author
from app.utils.permissions import require_role

router = APIRouter()

@router.get("/my-borrows")
def my_borrowed_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrows = (
        db.query(Borrow, Book.title)
        .join(Book, Book.id == Borrow.book_id)
        .filter(Borrow.user_id == current_user.id, Borrow.returned_at.is_(None))
        .all()
    )

    return [
        {
            "book_id": borrow.book_id,
            "title": title,
            "borrowed_at": borrow.borrowed_at,
            "due_date": borrow.due_date,
            "renewal_count": borrow.renewal_count,
            "is_overdue": borrow.is_overdue,
        }
        for borrow, title in borrows
    ]
@router.get("/my-books")
def my_written_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "author":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only authors can see this")

    author = db.query(Author).filter(Author.user_id == current_user.id).first()
    if author is None:
        return []
    books = db.query(Book).filter(Book.author_id == author.id).all()

    return books
@router.get("/borrowed-books")
def borrowed_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    require_role(current_user, "admin")
    rows = (
        db.query(Borrow, Book, User)
        .join(Book, Book.id == Borrow.book_id)
        .join(User, User.id == Borrow.user_id)
        .filter(Borrow.returned_at.is_(None))
        .order_by(Borrow.borrowed_at.desc(), Borrow.id.desc())
        .all()
    )
    return [
        {
            "id": borrow.id,
            "book_id": book.id,
            "title": book.title,
            "borrower_name": user.full_name or user.email,
            "borrower_email": user.email,
            "borrowed_at": borrow.borrowed_at,
            "due_date": borrow.due_date,
            "is_overdue": borrow.is_overdue,
        }
        for borrow, book, user in rows
    ]


@router.get("/stats")
def books_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Book.id)).scalar()
    available = db.query(func.count(Book.id)).filter(Book.is_available == True).scalar()
    borrowed = total - available

    return {
        "total": total,
        "available": available,
        "borrowed": borrowed
    }
