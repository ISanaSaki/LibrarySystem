# KonjDenj

KonjDenj is a Persian, right-to-left library app for browsing books, borrowing and returning loans, and managing reader and author accounts. It uses FastAPI, PostgreSQL, SQLAlchemy, Alembic, and JWT on the backend, with semantic HTML, CSS, and vanilla JavaScript modules on the frontend. No frontend build step is required.

## Features

- Browse, search, and filter books by title, author, and availability with server-side pagination
- View book details and borrow, return, or renew a loan once
- See due dates, overdue status, active loans, and full borrowing history
- Edit reader profile details and change a password after confirming the current password
- Let authors maintain their profile and manage their own books
- Let admins assign books to authors, manage books, view active loan reports, and activate or deactivate users
- Block sign-in and existing tokens for deactivated users
- Protect borrowing from concurrent requests and enforce the active-loan limit safely
- Support light and dark themes, responsive layouts, keyboard focus, and reduced motion
- Use locally hosted Vazirmatn fonts and accessible Persian RTL controls

## Requirements

- Docker Engine or Docker Desktop with Docker Compose
- Python 3.11 or newer for running tests outside Docker

## Configure and run

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Replace `SECRET_KEY` with a random value of at least 32 characters. For example:

```sh
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Set the same PostgreSQL password in `POSTGRES_PASSWORD` and in `DATABASE_URL`. The example secret is a placeholder and the application rejects it at startup.

Build and start the app and database:

```sh
docker compose up --build
```

The web app is available at <http://localhost:8001>, and the interactive API documentation is at <http://localhost:8001/docs>. The PostgreSQL port is bound to `127.0.0.1` on the host. Migrations run automatically when the web container starts.

The default loan period is 14 days and the default active-loan limit is 3 per reader. Set `DEFAULT_LOAN_DAYS` and `MAX_ACTIVE_LOANS_PER_USER` in `.env` to change those values.

Useful commands:

```sh
docker compose ps
docker compose logs -f web
docker compose restart
docker compose down
```

`docker compose down` keeps the named PostgreSQL volume. Do not use `docker compose down -v` unless you intend to delete the database volume.

## Create an administrator

Public registration supports reader (`user`) and author (`author`) accounts. Create an administrator from an interactive prompt:

```sh
docker compose exec web python -m app.scripts.create_admin
```

The script prompts for an email and password. Sign in at `/login.html` to open the admin panel.

## Pages

| Page | Description |
| --- | --- |
| `/` | Home page and library statistics |
| `/books.html` | Searchable, filterable, paginated book list |
| `/book.html?id=<book-id>` | Book details and borrow or return action |
| `/login.html` and `/register.html` | Sign in and create an account |
| `/my-borrows.html` | Active loans |
| `/profile.html` | Profile details, password, active loans, and history |
| `/author.html` | Author profile and book management |
| `/admin.html` | Library statistics, authors, books, loans, and user accounts |

## API overview

### Books

`GET /api/books/` accepts `q`, `page`, and `page_size` (1–100), plus the `author_id` and `is_available` filters. The response contains `items`, `total`, `page`, `page_size`, and `pages`. Page size defaults to 12. `GET /api/books/authors` returns the complete author list used by the author filter.

### Loans

| Method and path | Purpose |
| --- | --- |
| `POST /api/borrow/{book_id}` | Borrow an available book |
| `POST /api/borrow/return/{book_id}` | Return an active loan |
| `POST /api/borrow/renew/{book_id}` | Renew an active loan once |
| `GET /api/borrow/history` | Read the signed-in user's full loan history |

Loan responses include the due date and renewal count. The API reports whether an active loan is overdue.

### Profiles and administration

- `GET /api/users/me` and `PUT /api/users/me` read and update the signed-in user's profile
- `PUT /api/users/me/password` changes the password after checking the current password
- `GET /api/authors/me` reads the signed-in author's profile
- `GET /api/users/` lists users for admins
- `PATCH /api/users/{user_id}/status` activates or deactivates a user with `{ "is_active": true|false }`
- `GET /api/reports/borrowed-books` lists active loans with borrower, borrow date, due date, and overdue status

An admin cannot deactivate their own account. Deactivated users cannot sign in or use existing tokens. Login allows up to five failed attempts per IP and normalized email, plus a separate limit of 30 failed attempts per IP, within a 60-second window for each API process.

## Screenshots

### Home — desktop

<p align="center">
  <img src="docs/screenshots/home-1440.png" alt="KonjDenj home page on a desktop display" width="960">
</p>

### Books — desktop

<p align="center">
  <img src="docs/screenshots/books-1440.png" alt="KonjDenj book shelf on a desktop display" width="960">
</p>

### Home — mobile

<p align="center">
  <img src="docs/screenshots/home-360.png" alt="KonjDenj home page on a mobile display" width="360">
</p>

The display font stack prefers Markazi Text and falls back to the locally hosted Vazirmatn font. Vazirmatn is used for body text and controls.

## Tests

Install the pinned test dependencies:

```sh
python -m pip install -r requirements-dev.txt
```

Run the SQLite-backed tests:

```sh
python -m pytest -q
```

To include the PostgreSQL concurrency tests, set `TEST_DATABASE_URL` to a separate PostgreSQL test database whose name contains `test`. Do not point it at the development database. For example, in PowerShell:

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg2://postgres:<password>@127.0.0.1:5432/konjdenj_test"
python -m pytest -q
Remove-Item Env:TEST_DATABASE_URL
```

The test fixture checks the database name and rejects a test URL that points to the configured application database. GitHub Actions runs the full suite with a PostgreSQL service.

## Database migrations

Migrations run automatically on container startup. To apply them manually:

```sh
docker compose exec web alembic upgrade head
```
