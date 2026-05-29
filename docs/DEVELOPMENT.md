# Development Guide

This guide covers setting up the **Cable Connection Management System** (in-app brand: *Royal Cable Connection Center*) for local development, running the test and quality tooling, capturing UI screenshots, and resolving common issues.

For an explanation of how the codebase is organized (layers, modules, request flow), see [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## Prerequisites

| Requirement | Version / Notes |
| --- | --- |
| Python | **3.10+** (developed and tested on 3.14) |
| Git | Any recent version |
| pip + venv | Bundled with modern Python |

No external database is required to get started — the app defaults to **SQLite** (`sqlite:///./cable.db`) with zero configuration. You can later swap to PostgreSQL or MySQL by changing a single environment variable (`DATABASE_URL`).

---

## Local setup

The steps are identical on every platform except for the three lines that differ between shells (activating the virtualenv and copying `.env`). Both variants are shown below.

### Windows (PowerShell)

```powershell
# 1. Clone the repository and enter it
git clone https://github.com/aashishbharti04/cable-connection-management-system.git
cd cable-connection-management-system

# 2. Create an isolated virtual environment
python -m venv .venv

# 3. Activate it
.venv\Scripts\activate

# 4. Install the project in editable mode with dev dependencies
pip install -e ".[dev]"        # or: pip install -r requirements.txt

# 5. Create your local config from the template
copy .env.example .env

# 6. (Optional) seed demo data — creates user admin / Password123
python -m scripts.seed

# 7. Run the development server with auto-reload
uvicorn app.main:app --reload

# 8. Open the app
#    http://127.0.0.1:8000
```

### macOS / Linux (bash/zsh)

```bash
# 1. Clone the repository and enter it
git clone https://github.com/aashishbharti04/cable-connection-management-system.git
cd cable-connection-management-system

# 2. Create an isolated virtual environment
python -m venv .venv

# 3. Activate it
source .venv/bin/activate

# 4. Install the project in editable mode with dev dependencies
pip install -e ".[dev]"        # or: pip install -r requirements.txt

# 5. Create your local config from the template
cp .env.example .env

# 6. (Optional) seed demo data — creates user admin / Password123
python -m scripts.seed

# 7. Run the development server with auto-reload
uvicorn app.main:app --reload

# 8. Open the app
#    http://127.0.0.1:8000
```

### What each step does

1. **Clone** — pulls the source from GitHub and moves into the project root.
2. **`python -m venv .venv`** — creates a local virtual environment so dependencies stay isolated from your system Python.
3. **Activate** — puts the venv's `python`/`pip` on your `PATH` for the current shell session.
4. **`pip install -e ".[dev]"`** — installs the app in *editable* mode (your source edits take effect immediately) along with the development extras (test runner, linter, type checker). The `requirements.txt` alternative installs the same runtime dependencies.
5. **Copy `.env`** — creates a local config file from `.env.example`. The defaults are suitable for development (SQLite, `ENVIRONMENT=development`, `DEBUG` on). See [Configuration](#configuration) below.
6. **`python -m scripts.seed`** — populates the database with idempotent demo data. It is safe to run more than once. This is what creates the demo login (see next section).
7. **`uvicorn app.main:app --reload`** — starts the ASGI dev server. `--reload` watches your files and restarts automatically on change. On startup the app runs `init_db()` to create tables.
8. **Open** — the UI is served at `http://127.0.0.1:8000`.

---

## Seeding demo data

```bash
python -m scripts.seed
```

The seeder is **idempotent** — running it repeatedly will not create duplicates. After it completes you can sign in with:

| Field | Value |
| --- | --- |
| Username | `admin` |
| Password | `Password123` |

> Login is by **username** (one of the security improvements over the original console project, which logged in by password). The demo credentials only exist after you run the seed script.

---

## Configuration

Local configuration lives in `.env` (created from `.env.example`). Key settings:

| Variable | Purpose |
| --- | --- |
| `APP_NAME` | Display name for the application. |
| `ENVIRONMENT` | `development` or `production`. |
| `DEBUG` | Verbose errors / dev behavior toggle. |
| `SECRET_KEY` | Signs session cookies and CSRF tokens. **Required.** |
| `DATABASE_URL` | SQLAlchemy URL. Defaults to `sqlite:///./cable.db`. |
| `SESSION_HTTPS_ONLY` | Restricts session cookies to HTTPS. |
| `SESSION_MAX_AGE` | Session lifetime in seconds. |
| `HOST` / `PORT` | Bind address for the server. |

Generate a strong `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Swapping databases is a one-line change to `DATABASE_URL`:

```ini
# SQLite (default, zero-config)
DATABASE_URL=sqlite:///./cable.db

# PostgreSQL
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/cable

# MySQL
DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/cable
```

---

## Running the dev server

```bash
uvicorn app.main:app --reload
```

`app.main:app` points Uvicorn at the application object built by the `create_app()` factory. The `--reload` flag enables hot-reloading during development. The app is then available at `http://127.0.0.1:8000`.

Useful endpoints once running:

- `http://127.0.0.1:8000/` — landing page
- `http://127.0.0.1:8000/dashboard` — analytics dashboard
- `http://127.0.0.1:8000/docs` — interactive Swagger API docs
- `http://127.0.0.1:8000/redoc` — ReDoc API docs
- `http://127.0.0.1:8000/api/v1/health` — public health check

---

## Running tests

The project ships a pytest suite of **24 tests** under `tests/` (`test_auth`, `test_customers`, `test_maintenance`, `test_suggestions`, `test_security` — the last includes a test asserting that SQL-injection input is stored literally rather than executed).

Run the full suite:

```bash
pytest
```

Run a focused subset with the `-k` filter (matches test names):

```bash
pytest -k customers          # only customer tests
pytest -k "auth or security" # combine expressions
```

Measure coverage with `pytest --cov`:

```bash
pytest --cov
```

---

## Linting and formatting

Linting and formatting are handled by **Ruff**.

```bash
ruff check .     # lint
ruff format .    # auto-format
```

Run both before committing to keep the codebase consistent.

---

## Type checking (optional)

Static type checking is available via **mypy**:

```bash
mypy app
```

---

## Capturing screenshots

UI screenshots are generated with Playwright via `scripts/capture_screenshots.py`.

1. Install Playwright and its browser binary:

   ```bash
   pip install playwright
   python -m playwright install chromium
   ```

2. Start the app in one terminal:

   ```bash
   uvicorn app.main:app --reload
   ```

3. Run the capture script in another terminal:

   ```bash
   python -m scripts.capture_screenshots
   ```

The script drives a headless Chromium instance against the running server to capture the screenshots.

---

## Project layout

For a full breakdown of the layered architecture — `app/config.py`, `app/database.py`, `app/security.py`, the `models/`, `schemas/`, `services/`, and `routers/` packages, and how a request flows through them — see [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## Editor setup (recommended)

Install the **Ruff** extension for your editor (available for VS Code and others). It surfaces lint diagnostics inline and can format on save, keeping your changes in sync with `ruff check .` / `ruff format .` without leaving the editor. Point the extension at the project's `.venv` interpreter so it uses the same Ruff version installed by the dev dependencies.

---

## Troubleshooting

### Port already in use

If `8000` is occupied, run the server on a different port:

```bash
uvicorn app.main:app --reload --port 8001
```

Then open `http://127.0.0.1:8001`. (You can also set `PORT` in `.env`.)

### Missing `.env` or `SECRET_KEY`

If the app fails to start with a configuration error, make sure you created `.env` from the template and that it contains a `SECRET_KEY`:

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env

# Generate a value for SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the generated value into `SECRET_KEY` in your `.env`.

### Reset the database

When using the default SQLite backend, you can wipe all local data by deleting the database file and letting the app recreate the schema on next startup:

```bash
# Windows
del cable.db

# macOS/Linux
rm cable.db
```

Re-run `python -m scripts.seed` afterward if you want the demo data and `admin` / `Password123` login back.

---

## See also

- [ARCHITECTURE.md](./ARCHITECTURE.md) — codebase structure and design.
- Repository: <https://github.com/aashishbharti04/cable-connection-management-system>
- License: MIT — Aashish Bharti <aashish@marketdoctorsonline.com>
