# LibrarySystem

A same-origin library application with a FastAPI API and a Persian, right-to-left web interface. The backend uses PostgreSQL, SQLAlchemy, Alembic migrations, and JWT authentication. The frontend is semantic HTML, CSS, and vanilla JavaScript modules; it has no build step.

## Features

- Browse, search, and filter books by author and availability
- View book details and borrow or return books
- Manage a reader account and active loans
- Authors can maintain their profile and manage their own books
- Admins can assign books to authors, manage books, and view library reports
- Responsive layout, dark theme, keyboard focus states, and locally hosted fonts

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

The Compose database name is `library_db`. Migrations run when the web container starts. The repository's default web mapping is `8000:8000`, so the UI and API are available at `http://localhost:8000` and the API docs at `http://localhost:8000/docs`. If the host port is already in use, change only the left side of the `ports` mapping (for example, `8001:8000`) and use that host port in the URLs. In this development checkout the host port is `8001`.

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
- `/style-guide.html` — design system and icon motion sheet

## Screenshots

### Home — desktop

![Library home page at desktop width](docs/screenshots/home-1440.png)

### Books — desktop

![Book listing page at desktop width](docs/screenshots/books-1440.png)

### Home — mobile

![Library home page at mobile width](docs/screenshots/home-360.png)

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
