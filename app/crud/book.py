from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import Optional

from app.models.book import Book
from app.models.author import Author
from app.models.borrow import Borrow
from app.schemas.book import BookCreate, BookUpdate
from fastapi import HTTPException, status


def create_book(db: Session, book: BookCreate, author_id: int):
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Author not found"
    )
    db_book = Book(
        title=book.title,
        description=book.description,
        author_id=author_id
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def get_books(
    db: Session,
    author_id: Optional[int] = None,
    is_available: Optional[bool] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 12,
):
    query = db.query(Book)

    if author_id is not None:
        query = query.filter(Book.author_id == author_id)

    if is_available is not None:
        query = query.filter(Book.is_available == is_available)

    if search:
        query = query.filter(Book.title.ilike(f"%{search.strip()}%"))

    total = query.with_entities(func.count(Book.id)).scalar() or 0
    items = (
        query.order_by(Book.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }


def get_book(db: Session, book_id: int):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    return book


def update_book(db: Session, book: Book, data: BookUpdate):
    for field, value in data.dict(exclude_unset=True).items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book: Book):
    has_history = db.query(Borrow.id).filter(Borrow.book_id == book.id).first()
    if has_history:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This book has borrow history and cannot be deleted",
        )
    db.delete(book)
    db.commit()
