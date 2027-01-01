from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.schemas.author import AuthorCreate, AuthorResponse, AuthorSummary, AuthorUpdate
from app.crud.author import create_author, get_author_by_user_id, get_authors
from app.utils.permissions import require_role

router = APIRouter()


@router.get("/", response_model=list[AuthorSummary])
def list_authors(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    require_role(current_user, "admin")
    return get_authors(db)


@router.post("/", response_model=AuthorResponse)
def create_author_profile(
    author_data: AuthorCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    require_role(current_user, "author")
    existing = get_author_by_user_id(db, current_user.id)
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Author profile already exists"
        )

    author = create_author(
        db=db,
        user_id=current_user.id,
        display_name=author_data.display_name,
        bio=author_data.bio
    )

    return author


@router.get("/me", response_model=AuthorResponse)
def get_my_author_profile(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    require_role(current_user, "author")
    author = get_author_by_user_id(db, current_user.id)
    if not author:
        raise HTTPException(status_code=404, detail="Author profile not found")
    return author


@router.put("/me", response_model=AuthorResponse)
def update_author_profile(
    author_data: AuthorUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    require_role(current_user, "author")
    author = get_author_by_user_id(db, current_user.id)
    if not author:
        raise HTTPException(status_code=404, detail="Author profile not found")
    for field, value in author_data.model_dump(exclude_unset=True).items():
        setattr(author, field, value)
    db.commit()
    db.refresh(author)
    return author
