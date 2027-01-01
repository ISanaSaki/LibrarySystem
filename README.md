# KonjDenj

A same-origin library application with a FastAPI API and a Persian, right-to-left web interface. The backend uses PostgreSQL, SQLAlchemy, Alembic migrations, and JWT authentication. The frontend is semantic HTML, CSS, and vanilla JavaScript modules; it has no build step.

## Features

- Browse, search, and filter books by author and availability
- View book details and borrow, return, or renew a loan once
- Track due dates, overdue loans, and complete borrowing history
- Manage a reader account and active loans
- Authors can maintain their profile and manage their own books
- Admins can assign books to authors, manage books and user accounts, and view loan reports
- Responsive Persian RTL layout with light and dark themes, keyboard focus states, and locally hosted Vazirmatn font
- Scroll-triggered reveal effects and animated library statistics
- Subtle book-card tilt, animated dialogs, and toast feedback
- Reduced-motion support for visitors who prefer less animation

## Requirements

- Docker Engine or Docker Desktop with the Compose plugin
- Python 3.11+ only if you want to run the test suite outside Docker

## Configure and run

Create a local environment file from the example:

```powershell
Copy-Item .env.example .env
```

Set a random `SECRET_KEY` of at least 32 characters in `.env` (for example, generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Set the same PostgreSQL password in `POSTGRES_PASSWORD` and in `DATABASE_URL`.

Build and start the services:

```sh
docker compose up --build
```

The Compose database name is `KonjDenj_db`. Migrations run when the web container starts. `DEFAULT_LOAN_DAYS` defaults to `14`, and `MAX_ACTIVE_LOANS_PER_USER` defaults to `3`. The UI and API are available at `http://localhost:8001`, and the API docs are at `http://localhost:8001/docs`.

Useful commands:

```sh
docker compose ps
docker compose logs -f web
docker compose down
```

## Create an administrator

Public registration accepts reader (`user`) and author (`author`) roles. Create an administrator from an interactive prompt so the password is not included in shell history:

```sh
docker compose exec web python -m app.scripts.create_admin
```

The script asks for an email and password. Sign in at `/login.html` with that email and password to open the admin panel.

## Pages

- `/` — home page and library statistics
- `/books.html` — searchable and filterable book list
- `/book.html?id=<book-id>` — book details and borrow/return action
- `/login.html` and `/register.html` — authentication
- `/my-borrows.html` — active loans for the signed-in reader
- `/profile.html` — profile details, password, active loans, and history
- `/author.html` — author profile and book management
- `/admin.html` — author assignment, book management, statistics, and borrowed books

Borrow, return, and renew books with `POST /api/borrow/{book_id}`, `POST /api/borrow/return/{book_id}`, and `POST /api/borrow/renew/{book_id}`. A loan is due after `DEFAULT_LOAN_DAYS` and can be renewed once.

`GET /api/books/` accepts `q`, `page`, and `page_size` (1–100), along with the existing `author_id` and `is_available` filters. It returns `{ items, total, page, page_size, pages }`. `GET /api/books/authors` returns the complete author list used by the filter.

Admins can list users at `GET /api/users/` and activate or deactivate one with `PATCH /api/users/{user_id}/status` and `{ "is_active": true|false }`. Deactivated accounts cannot log in or use existing access tokens. `GET /api/reports/borrowed-books` returns active loans with borrower, borrow date, due date, and overdue status.

## Screenshots

### Home (desktop)

![KonjDenj home page full desktop view](docs/screenshots/home-desktop-full.png)

The display font stack prefers Markazi Text and falls back to the locally hosted Vazirmatn font. Vazirmatn is used for body text and controls.

## Tests

Install the pinned test dependencies and run the backend suite:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Most tests use an isolated in-memory SQLite database. PostgreSQL concurrency tests run only when `TEST_DATABASE_URL` points to a separate PostgreSQL test database whose name contains `test`; they never use the configured application database. Set that variable before running the suite to include the PostgreSQL tests. Login rejects requests after five failed attempts from one address in a 60-second window for each API process.

## Database migrations

Migrations are applied automatically on container startup. To run them manually:

```sh
docker compose exec web alembic upgrade head
```
