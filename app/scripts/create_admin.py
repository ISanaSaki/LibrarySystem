"""Create an administrator account without exposing credentials in shell history."""

from getpass import getpass

from app.crud.user import create_user, get_user_by_email
from app.db.session import SessionLocal
from app.core.security import MIN_PASSWORD_LENGTH


def main() -> None:
    email = input("Admin email: ").strip()
    password = getpass("Admin password: ")
    if not email or not password:
        raise SystemExit("Email and password are required.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise SystemExit(f"Admin password must be at least {MIN_PASSWORD_LENGTH} characters.")

    db = SessionLocal()
    try:
        if get_user_by_email(db, email):
            raise SystemExit("A user with that email already exists.")
        create_user(db, email=email, password=password, role="admin")
        print("Admin account created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
