from app.crud.author import create_author
from app.crud.user import create_user
from conftest import login_headers


def test_registration_login_and_me(client):
    denied = client.post(
        "/api/auth/register",
        json={"email": "admin@example.com", "password": "password", "role": "admin"},
    )
    assert denied.status_code == 422

    created = client.post(
        "/api/auth/register",
        json={"email": "reader@example.com", "password": "password"},
    )
    assert created.status_code == 200
    assert created.json()["role"] == "user"
    headers = login_headers(client, "reader@example.com", "password")
    me = client.get("/api/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "reader@example.com"
    assert me.json()["author_id"] is None


def test_roles_author_profile_and_admin_author_listing(client):
    author_response = client.post(
        "/api/auth/register",
        json={"email": "writer@example.com", "password": "password", "role": "author"},
    )
    assert author_response.status_code == 200
    author_headers = login_headers(client, "writer@example.com", "password")
    assert client.post("/api/authors/", json={"display_name": "Writer"}, headers=author_headers).status_code == 200
    created_book = client.post(
        "/api/books/", json={"title": "A Test Book"}, headers=author_headers
    )
    assert created_book.status_code == 200
    assert created_book.json()["author"]["display_name"] == "Writer"
    assert "email" not in created_book.json()["author"]

    db = client.app.state.testing_session_local()
    try:
        admin = create_user(db, "admin@example.com", "password", "admin")
        user = create_user(db, "ordinary@example.com", "password", "user")
        writer = create_user(db, "other-writer@example.com", "password", "author")
        create_author(db, writer.id, "Other Writer")
        admin_id = admin.id
        user_id = user.id
    finally:
        db.close()

    admin_headers = login_headers(client, "admin@example.com", "password")
    user_headers = login_headers(client, "ordinary@example.com", "password")
    assert client.get("/api/authors/", headers=user_headers).status_code == 403
    authors = client.get("/api/authors/", headers=admin_headers)
    assert authors.status_code == 200
    assert all("email" not in author for author in authors.json())
    admin_book = client.post(
        "/api/books/",
        json={"title": "Admin Assigned", "author_id": authors.json()[0]["id"]},
        headers=admin_headers,
    )
    assert admin_book.status_code == 200
    assert admin_book.json()["author_id"] == authors.json()[0]["id"]
    assert client.post("/api/books/", json={"title": "Denied"}, headers=user_headers).status_code == 403
    assert client.get("/api/users/me", headers=admin_headers).json()["id"] == admin_id
    assert client.get("/api/users/me", headers=user_headers).json()["id"] == user_id


def test_borrow_return_history_and_delete_conflict(client):
    client.post(
        "/api/auth/register",
        json={"email": "writer@example.com", "password": "password", "role": "author"},
    )
    author_headers = login_headers(client, "writer@example.com", "password")
    client.post("/api/authors/", json={"display_name": "Writer"}, headers=author_headers)
    book = client.post("/api/books/", json={"title": "Borrow Me"}, headers=author_headers).json()

    client.post("/api/auth/register", json={"email": "reader@example.com", "password": "password"})
    reader_headers = login_headers(client, "reader@example.com", "password")
    borrowed = client.post(f"/api/borrow/borrow/{book['id']}", headers=reader_headers)
    assert borrowed.status_code == 200
    assert client.get("/api/reports/my-borrows", headers=reader_headers).json()[0]["title"] == "Borrow Me"
    assert client.delete(f"/api/books/{book['id']}", headers=author_headers).status_code == 409
    returned = client.post(f"/api/borrow/return/{book['id']}", headers=reader_headers)
    assert returned.status_code == 200
    assert returned.json()["returned_at"] is not None


def test_borrowed_report_requires_admin(client):
    response = client.get("/api/reports/borrowed-books")
    assert response.status_code == 401


def test_frontend_and_api_docs_are_served(client):
    home = client.get("/")
    guide = client.get("/style-guide.html")
    docs = client.get("/docs")
    assert home.status_code == 200 and "برای هر قصه" in home.text
    assert guide.status_code == 200 and "شیت آیکون و حرکت" in guide.text
    assert docs.status_code == 200
    for path in (
        "/books.html",
        "/book.html",
        "/login.html",
        "/register.html",
        "/my-borrows.html",
        "/author.html",
        "/admin.html",
        "/404.html",
    ):
        assert client.get(path).status_code == 200


def test_custom_frontend_404_keeps_api_routes(client):
    page = client.get("/no-such-page")
    api = client.get("/api/reports/stats")
    assert page.status_code == 404 and "صفحه پیدا نشد" in page.text
    assert api.status_code == 200 and set(api.json()) == {"total", "available", "borrowed"}

