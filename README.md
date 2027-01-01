# KonjDenj

A same-origin library application with a FastAPI API and a Persian, right-to-left web interface. The backend uses PostgreSQL, SQLAlchemy, Alembic migrations, and JWT authentication. The frontend is semantic HTML, CSS, and vanilla JavaScript modules; it has no build step.

## Features

- Browse, search, and filter books by author and availability
- View book details and borrow or return books
- Manage a reader account and active loans
- Authors can maintain their profile and manage their own books
- Admins can assign books to authors, manage books, and view library reports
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

Set a strong, random `SECRET_KEY` in `.env` (for example, generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Set the same PostgreSQL password in `POSTGRES_PASSWORD` and in `DATABASE_URL`.

Build and start the services:

```sh
docker compose up --build
```

The Compose database name is `KonjDenj_db`. Migrations run when the web container starts. The UI and API are available at `http://localhost:8001`, and the API docs are at `http://localhost:8001/docs`.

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
- `/author.html` — author profile and book management
- `/admin.html` — author assignment, book management, statistics, and borrowed books

## Screenshots

### Home (desktop)

![KonjDenj home page at 1440 pixels wide](docs/screenshots/home-1440.png)

### Books (desktop)

![KonjDenj book listing at 1440 pixels wide](docs/screenshots/books-1440.png)

### Home (mobile)

![KonjDenj home page at 360 pixels wide](docs/screenshots/home-360.png)

The display font stack prefers Markazi Text and falls back to the locally hosted Vazirmatn font. Vazirmatn is used for body text and controls.

## Tests

Run the backend tests with the project environment:

```sh
python -m pytest -q
```

The tests use an isolated SQLite database and do not connect to the Compose PostgreSQL database.

## Database migrations

Migrations are applied automatically on container startup. To run them manually:

```sh
docker compose exec web alembic upgrade head
```
