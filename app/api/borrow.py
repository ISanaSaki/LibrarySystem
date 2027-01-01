from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.book import Book
from app.schemas.borrow import BorrowResponse
from app.schemas.borrow import BorrowHistoryItem
from app.models.borrow import Borrow
from app.crud.borrow import borrow_book, return_book, renew_book

router = APIRouter()


@router.get("/history", response_model=list[BorrowHistoryItem])
def borrow_history(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    rows = (
        db.query(Borrow, Book.title)
        .join(Book, Book.id == Borrow.book_id)
        .filter(Borrow.user_id == current_user.id)
        .order_by(Borrow.borrowed_at.desc(), Borrow.id.desc())
        .all()
    )
    return [
        {
            "id": borrow.id,
            "book_id": borrow.book_id,
            "title": title,
            "borrowed_at": borrow.borrowed_at,
            "due_date": borrow.due_date,
            "returned_at": borrow.returned_at,
            "renewal_count": borrow.renewal_count,
            "is_overdue": borrow.is_overdue,
        }
        for borrow, title in rows
    ]


@router.post("/{book_id}", response_model=BorrowResponse)
def borrow_book_api(
    book_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return borrow_book(db, current_user.id, book)


@router.post("/return/{book_id}", response_model=BorrowResponse)
def return_book_api(
    book_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return return_book(db, current_user.id, book)


@router.post("/renew/{book_id}", response_model=BorrowResponse)
def renew_book_api(
    book_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return renew_book(db, current_user.id, book)
