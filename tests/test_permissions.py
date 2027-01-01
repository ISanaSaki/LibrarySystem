import pytest

from conftest import login_headers, register


PROTECTED_ENDPOINTS = [
    ("GET", "/api/users/me", None),
    ("PUT", "/api/users/me", {"full_name": "Reader"}),
    ("PUT", "/api/users/me/password", {"current_password": "old-password", "new_password": "new-password"}),
    ("GET", "/api/users/", None),
    ("PATCH", "/api/users/1/status", {"is_active": False}),
    ("GET", "/api/authors/", None),
    ("POST", "/api/authors/", {"display_name": "Writer"}),
    ("GET", "/api/authors/me", None),
    ("PUT", "/api/authors/me", {"display_name": "Writer Updated"}),
    ("POST", "/api/books/", {"title": "New Book", "author_id": 1}),
    ("PUT", "/api/books/1", {"title": "Updated Book"}),
    ("DELETE", "/api/books/1", None),
    ("GET", "/api/borrow/history", None),
    ("POST", "/api/borrow/1", None),
    ("POST", "/api/borrow/return/1", None),
    ("POST", "/api/borrow/renew/1", None),
    ("GET", "/api/reports/my-borrows", None),
    ("GET", "/api/reports/my-books", None),
    ("GET", "/api/reports/borrowed-books", None),
]


def make_reader_and_book(client):
    assert register(client, "permission-author@example.com", password="writer-password", role="author").status_code == 200
    author_headers = login_headers(client, "permission-author@example.com", "writer-password")
    assert client.post("/api/authors/", json={"display_name": "Writer"}, headers=author_headers).status_code == 200
    book = client.post("/api/books/", json={"title": "Permission Book"}, headers=author_headers).json()
    assert register(client, "permission-reader@example.com", password="reader-password").status_code == 200
    reader_headers = login_headers(client, "permission-reader@example.com", "reader-password")
    reader_id = client.get("/api/users/me", headers=reader_headers).json()["id"]
    return reader_headers, book["id"], reader_id


@pytest.mark.parametrize("method,path,body", PROTECTED_ENDPOINTS)
def test_protected_endpoints_reject_missing_authentication(client, method, path, body):
    make_reader_and_book(client)
    response = client.request(method, path, json=body)
    assert response.status_code == 401, f"{method} {path}: {response.text}"


FORBIDDEN_FOR_READER = [
    ("GET", "/api/users/", None),
    ("PATCH", "/api/users/{reader_id}/status", {"is_active": False}),
    ("GET", "/api/authors/", None),
    ("POST", "/api/authors/", {"display_name": "Writer"}),
    ("GET", "/api/authors/me", None),
    ("PUT", "/api/authors/me", {"display_name": "Writer Updated"}),
    ("POST", "/api/books/", {"title": "Denied Book"}),
    ("PUT", "/api/books/{book_id}", {"title": "Denied Edit"}),
    ("DELETE", "/api/books/{book_id}", None),
    ("GET", "/api/reports/my-books", None),
    ("GET", "/api/reports/borrowed-books", None),
]


@pytest.mark.parametrize("method,path,body", FORBIDDEN_FOR_READER)
def test_role_protected_endpoints_reject_reader(client, method, path, body):
    headers, book_id, reader_id = make_reader_and_book(client)
    path = path.format(book_id=book_id, reader_id=reader_id)
    response = client.request(method, path, json=body, headers=headers)
    assert response.status_code == 403, f"{method} {path}: {response.text}"
