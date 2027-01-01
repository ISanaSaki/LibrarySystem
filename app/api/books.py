from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import get_db
from app.schemas.book import BookCreate, BookUpdate, BookOut, BookPage
from app.crud import book as crud_book
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.author import Author
from app.schemas.author import AuthorSummary
from app.utils.permissions import require_author, require_book_owner

router = APIRouter()


@router.post("/", response_model=BookOut)
def create_book(
    book: BookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    require_author(current_user)
    if current_user.role == "admin":
        if book.author_id is None:
            raise HTTPException(status_code=422, detail="Admin must provide an author_id")
        author_id = book.author_id
    else:
        if current_user.author is None:
            raise HTTPException(status_code=400, detail="Create an author profile before creating books")
        if book.author_id is not None and book.author_id != current_user.author.id:
            raise HTTPException(status_code=403, detail="Authors can only assign books to their own profile")
        author_id = current_user.author.id
    return crud_book.create_book(db=db, book=book, author_id=author_id)

@router.get("/", response_model=BookPage)
def list_books(
    author_id: Optional[int] = None,
    is_available: Optional[bool] = None,
    q: Optional[str] = None,
    page: int = 1,
    page_size: int = 12,
    db: Session = Depends(get_db)
):
    if page < 1:
        raise HTTPException(status_code=422, detail="page must be at least 1")
    if page_size < 1 or page_size > 100:
        raise HTTPException(status_code=422, detail="page_size must be between 1 and 100")
    return crud_book.get_books(db, author_id, is_available, q, page, page_size)


@router.get("/authors", response_model=list[AuthorSummary])
def list_book_authors(db: Session = Depends(get_db)):
    return db.query(Author).order_by(Author.display_name, Author.id).all()


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = crud_book.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.put("/{book_id}", response_model=BookOut)
def update_book(
    book_id: int,
    data: BookUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    book = crud_book.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    require_book_owner(current_user, book)
    return crud_book.update_book(db, book, data)


@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    book = crud_book.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    require_book_owner(current_user, book)
    crud_book.delete_book(db, book)
    return {"detail": "Book deleted"}
