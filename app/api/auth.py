from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserOut
from app.schemas.token import Token
from app.core.security import verify_password, create_access_token
from app.crud.user import get_user_by_email, create_user
from app.core.rate_limit import login_rate_limiter

router = APIRouter()


@router.post("/register", response_model=UserOut)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    if user_in.role not in {"user", "author"}:
        raise HTTPException(status_code=422, detail="Role must be user or author")
    if get_user_by_email(db, user_in.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    user = create_user(
        db,
        email=user_in.email,
        password=user_in.password,
        role=user_in.role,
    )
    return user


@router.post("/login", response_model=Token)
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    source = request.client.host if request.client else "unknown"
    normalized_email = form_data.username.strip().casefold()
    login_rate_limiter.check(source, normalized_email)
    user = get_user_by_email(db, form_data.username)
    if not user or not user.is_active or not verify_password(form_data.password, user.hashed_password):
        login_rate_limiter.record_failure(source, normalized_email)
        raise HTTPException(status_code=400, detail="Invalid credentials")

    login_rate_limiter.clear_account(source, normalized_email)
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {"access_token": access_token,
            "token_type":"bearer"}
