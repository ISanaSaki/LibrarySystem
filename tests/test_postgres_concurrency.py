from concurrent.futures import ThreadPoolExecutor

from app.models.borrow import Borrow
from conftest import login_headers


def test_concurrent_borrow_requests_only_create_one_active_loan(postgres_client):
    client = postgres_client

    assert client.post(
        "/api/auth/register",
        json={"email": "writer@example.com", "password": "password", "role": "author"},
    ).status_code == 200
    author_headers = login_headers(client, "writer@example.com", "password")
    assert client.post(
        "/api/authors/", json={"display_name": "Writer"}, headers=author_headers
    ).status_code == 200
    book = client.post(
        "/api/books/", json={"title": "Concurrent Borrow"}, headers=author_headers
    ).json()

    reader_headers = []
    for email in ("reader-one@example.com", "reader-two@example.com"):
        assert client.post(
            "/api/auth/register", json={"email": email, "password": "password"}
        ).status_code == 200
        reader_headers.append(login_headers(client, email, "password"))

    def borrow(headers):
        return client.post(f"/api/borrow/{book['id']}", headers=headers)

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(borrow, reader_headers))

    assert sorted(response.status_code for response in responses) == [200, 400]
    failed = next(response for response in responses if response.status_code == 400)
    assert failed.json() == {"detail": "Book is not available"}

    db = client.app.state.testing_session_local()
    try:
        active_loans = (
            db.query(Borrow)
            .filter(Borrow.book_id == book["id"], Borrow.returned_at.is_(None))
            .count()
        )
        assert active_loans == 1
    finally:
        db.close()


def test_concurrent_borrows_respect_active_loan_limit(postgres_client):
    client = postgres_client
    assert client.post(
        "/api/auth/register",
        json={"email": "limit-writer@example.com", "password": "password", "role": "author"},
    ).status_code == 200
    author_headers = login_headers(client, "limit-writer@example.com", "password")
    assert client.post(
        "/api/authors/", json={"display_name": "Limit Writer"}, headers=author_headers
    ).status_code == 200
    books = [
        client.post(
            "/api/books/", json={"title": f"Limit Book {index}"}, headers=author_headers
        ).json()
        for index in range(4)
    ]
    assert client.post(
        "/api/auth/register", json={"email": "limited-reader@example.com", "password": "password"}
    ).status_code == 200
    reader_headers = login_headers(client, "limited-reader@example.com", "password")

    def borrow(book):
        return client.post(f"/api/borrow/{book['id']}", headers=reader_headers)

    with ThreadPoolExecutor(max_workers=4) as executor:
        responses = list(executor.map(borrow, books))

    assert sorted(response.status_code for response in responses) == [200, 200, 200, 400]
    db = client.app.state.testing_session_local()
    try:
        active_count = db.query(Borrow).filter(Borrow.returned_at.is_(None)).count()
        assert active_count == 3
    finally:
        db.close()
