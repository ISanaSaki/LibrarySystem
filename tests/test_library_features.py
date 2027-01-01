from datetime import datetime, timedelta

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.user import User
from conftest import login_headers, register


def make_author_book(client, email, title):
    assert register(client, email, password="writer-password", role="author").status_code == 200
    headers = login_headers(client, email, "writer-password")
    assert client.post("/api/authors/", json={"display_name": "Writer"}, headers=headers).status_code == 200
    return headers, client.post("/api/books/", json={"title": title}, headers=headers).json()


def test_book_pagination_search_and_filters(client):
    author_headers, first_book = make_author_book(client, "page-author@example.com", "Searchable One")
    for title in ("Searchable Two", "Other Three", "Other Four"):
        assert client.post("/api/books/", json={"title": title}, headers=author_headers).status_code == 200

    first_page = client.get("/api/books/?page=1&page_size=2")
    assert first_page.status_code == 200
    assert first_page.json()["total"] == 4
    assert len(first_page.json()["items"]) == 2
    assert first_page.json()["pages"] == 2

    filtered = client.get(f"/api/books/?q=Searchable&author_id={first_book['author_id']}&is_available=true")
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 2
    assert {book["title"] for book in filtered.json()["items"]} == {"Searchable One", "Searchable Two"}
    assert client.get("/api/books/authors").json()[0]["id"] == first_book["author_id"]


def test_loans_include_due_date_and_allow_one_renewal(client):
    _, book = make_author_book(client, "loan-author@example.com", "Renewal Book")
    assert register(client, "loan-reader@example.com", password="reader-password").status_code == 200
    reader_headers = login_headers(client, "loan-reader@example.com", "reader-password")

    borrowed = client.post(f"/api/borrow/{book['id']}", headers=reader_headers)
    assert borrowed.status_code == 200
    due_date = datetime.fromisoformat(borrowed.json()["due_date"])
    borrowed_at = datetime.fromisoformat(borrowed.json()["borrowed_at"])
    assert timedelta(days=13, hours=23) < due_date - borrowed_at < timedelta(days=14, minutes=1)
    assert borrowed.json()["renewal_count"] == 0

    renewed = client.post(f"/api/borrow/renew/{book['id']}", headers=reader_headers)
    assert renewed.status_code == 200
    assert renewed.json()["renewal_count"] == 1
    renewed_due = datetime.fromisoformat(renewed.json()["due_date"])
    assert renewed_due > due_date
    assert client.post(f"/api/borrow/renew/{book['id']}", headers=reader_headers).status_code == 400
    assert client.get("/api/borrow/history", headers=reader_headers).json()[0]["due_date"]


def test_active_loan_limit_and_return_free_a_slot(client, monkeypatch):
    monkeypatch.setattr(settings, "MAX_ACTIVE_LOANS_PER_USER", 2)
    author_headers, first_book = make_author_book(client, "limit-author@example.com", "Limit One")
    second_book = client.post("/api/books/", json={"title": "Limit Two"}, headers=author_headers).json()
    third_book = client.post("/api/books/", json={"title": "Limit Three"}, headers=author_headers).json()
    assert register(client, "limit-reader@example.com", password="reader-password").status_code == 200
    reader_headers = login_headers(client, "limit-reader@example.com", "reader-password")

    assert client.post(f"/api/borrow/{first_book['id']}", headers=reader_headers).status_code == 200
    assert client.post(f"/api/borrow/{second_book['id']}", headers=reader_headers).status_code == 200
    rejected = client.post(f"/api/borrow/{third_book['id']}", headers=reader_headers)
    assert rejected.status_code == 400
    assert rejected.json()["detail"] == "Active loan limit reached"
    assert client.post(f"/api/borrow/return/{first_book['id']}", headers=reader_headers).status_code == 200
    assert client.post(f"/api/borrow/{third_book['id']}", headers=reader_headers).status_code == 200


def test_admin_can_list_and_deactivate_users_and_tokens_stop_working(client):
    assert register(client, "managed-reader@example.com", password="reader-password").status_code == 200
    reader_headers = login_headers(client, "managed-reader@example.com", "reader-password")
    db = client.app.state.testing_session_local()
    try:
        admin = User(
            email="phase3-admin@example.com",
            hashed_password=get_password_hash("admin-password"),
            role="admin",
        )
        db.add(admin)
        db.commit()
        admin_id = admin.id
    finally:
        db.close()
    admin_headers = login_headers(client, "phase3-admin@example.com", "admin-password")

    users = client.get("/api/users/", headers=admin_headers)
    assert users.status_code == 200
    managed = next(user for user in users.json() if user["email"] == "managed-reader@example.com")
    assert "hashed_password" not in managed
    assert client.patch(
        f"/api/users/{managed['id']}/status", json={"is_active": False}, headers=admin_headers
    ).status_code == 200
    assert client.get("/api/users/me", headers=reader_headers).status_code == 401
    assert client.post(
        "/api/auth/login",
        data={"username": "managed-reader@example.com", "password": "reader-password"},
    ).status_code == 400
    assert client.patch(
        f"/api/users/{managed['id']}/status", json={"is_active": True}, headers=admin_headers
    ).json()["is_active"] is True
    assert client.get("/api/users/me", headers=reader_headers).status_code == 200
    assert admin_id > 0


def test_admin_loan_report_contains_borrower_and_due_date(client):
    _, book = make_author_book(client, "report-author@example.com", "Report Book")
    assert register(client, "report-reader@example.com", password="reader-password").status_code == 200
    reader_headers = login_headers(client, "report-reader@example.com", "reader-password")
    assert client.post(f"/api/borrow/{book['id']}", headers=reader_headers).status_code == 200

    db = client.app.state.testing_session_local()
    try:
        admin = User(
            email="report-admin@example.com",
            hashed_password=get_password_hash("admin-password"),
            role="admin",
        )
        db.add(admin)
        db.commit()
    finally:
        db.close()
    admin_headers = login_headers(client, "report-admin@example.com", "admin-password")
    report = client.get("/api/reports/borrowed-books", headers=admin_headers)
    assert report.status_code == 200
    row = report.json()[0]
    assert row["borrower_name"] == "report-reader@example.com"
    assert row["borrowed_at"] and row["due_date"]
