from fastapi import HTTPException, status
from app.models.user import User
from app.models.book import Book


def has_any_role(user: User, roles: tuple[str, ...]) -> bool:
    return user.role in roles


def require_roles(user: User, roles: tuple[str, ...], detail: str):
    if not has_any_role(user, roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )
    return user


def require_author(user: User):
    return require_roles(user, ("author", "admin"), "Only authors can perform this action")


def require_role(user: User, role: str):
    return require_roles(user, (role,), f"Only {role}s can perform this action")


def require_book_owner(user: User, book: Book):
    if has_any_role(user, ("admin",)):
        return

    if book.author.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the owner of this book"
        )
