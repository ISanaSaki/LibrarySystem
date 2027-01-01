import importlib

import pytest
from pydantic import ValidationError

from app.schemas.author import AuthorCreate, AuthorUpdate
from app.schemas.book import BookCreate, BookUpdate
from app.schemas.user import UserCreate


def test_book_titles_are_trimmed_and_cannot_be_blank_or_null():
    assert BookCreate(title="  The Book  ").title == "The Book"
    assert BookUpdate(title="  Updated  ").title == "Updated"

    for value in ("   ", None):
        with pytest.raises(ValidationError):
            BookCreate(title=value)
        with pytest.raises(ValidationError):
            BookUpdate(title=value)


def test_author_display_names_are_trimmed_and_cannot_be_blank_or_null():
    assert AuthorCreate(display_name="  Writer  ").display_name == "Writer"
    assert AuthorUpdate(display_name="  New name  ").display_name == "New name"

    for value in ("   ", None):
        with pytest.raises(ValidationError):
            AuthorCreate(display_name=value)
        with pytest.raises(ValidationError):
            AuthorUpdate(display_name=value)


def test_book_update_cannot_accept_availability():
    assert "is_available" not in BookUpdate.model_fields
    with pytest.raises(ValidationError):
        BookUpdate(is_available=False)


def test_registration_password_requires_eight_characters():
    with pytest.raises(ValidationError):
        UserCreate(email="reader@example.com", password="short")
    assert UserCreate(email="reader@example.com", password="password").password == "password"


def test_create_admin_rejects_short_password_before_database_access(monkeypatch):
    create_admin = importlib.import_module("app.scripts.create_admin")
    monkeypatch.setattr("builtins.input", lambda _: "admin@example.com")
    monkeypatch.setattr(create_admin, "getpass", lambda _: "short")

    with pytest.raises(SystemExit, match="at least 8 characters"):
        create_admin.main()
