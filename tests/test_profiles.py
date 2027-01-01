from conftest import login_headers, register


def test_user_profile_update_and_password_change(client):
    assert register(client, "profile@example.com", password="original-password").status_code == 200
    headers = login_headers(client, "profile@example.com", "original-password")

    profile = client.get("/api/users/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["full_name"] is None
    assert profile.json()["phone"] is None
    assert profile.json()["created_at"]

    updated = client.put(
        "/api/users/me",
        json={"full_name": "  Reader Name  ", "phone": " 09120000000 "},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["full_name"] == "Reader Name"
    assert updated.json()["phone"] == "09120000000"
    assert updated.json()["role"] == "user"
    assert client.put("/api/users/me", json={"role": "admin"}, headers=headers).status_code == 422

    wrong = client.put(
        "/api/users/me/password",
        json={"current_password": "wrong-password", "new_password": "next-password"},
        headers=headers,
    )
    assert wrong.status_code == 400
    changed = client.put(
        "/api/users/me/password",
        json={"current_password": "original-password", "new_password": "next-password"},
        headers=headers,
    )
    assert changed.status_code == 200
    assert client.post(
        "/api/auth/login",
        data={"username": "profile@example.com", "password": "original-password"},
    ).status_code == 400
    assert client.post(
        "/api/auth/login",
        data={"username": "profile@example.com", "password": "next-password"},
    ).status_code == 200


def test_author_can_read_own_profile(client):
    assert register(client, "author-profile@example.com", password="writer-password", role="author").status_code == 200
    headers = login_headers(client, "author-profile@example.com", "writer-password")
    created = client.post(
        "/api/authors/", json={"display_name": "Writer", "bio": "A short bio"}, headers=headers
    )
    assert created.status_code == 200

    profile = client.get("/api/authors/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["display_name"] == "Writer"
    assert profile.json()["bio"] == "A short bio"


def test_borrow_history_includes_returned_and_active_loans(client):
    assert register(client, "writer@example.com", password="writer-password", role="author").status_code == 200
    author_headers = login_headers(client, "writer@example.com", "writer-password")
    assert client.post("/api/authors/", json={"display_name": "Writer"}, headers=author_headers).status_code == 200
    book = client.post("/api/books/", json={"title": "History Book"}, headers=author_headers).json()

    assert register(client, "reader@example.com", password="reader-password").status_code == 200
    reader_headers = login_headers(client, "reader@example.com", "reader-password")
    assert client.post(f"/api/borrow/{book['id']}", headers=reader_headers).status_code == 200
    first_history = client.get("/api/borrow/history", headers=reader_headers)
    assert first_history.status_code == 200
    assert len(first_history.json()) == 1
    assert first_history.json()[0]["returned_at"] is None

    assert client.post(f"/api/borrow/return/{book['id']}", headers=reader_headers).status_code == 200
    assert client.post(f"/api/borrow/{book['id']}", headers=reader_headers).status_code == 200
    history = client.get("/api/borrow/history", headers=reader_headers)
    assert len(history.json()) == 2
    assert {loan["returned_at"] is None for loan in history.json()} == {True, False}


def test_profile_page_is_served(client):
    assert client.get("/profile.html").status_code == 200
