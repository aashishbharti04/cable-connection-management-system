<div align="center">

# Cable Connection Management System

**A modern, production-ready cable connection management system** — customers, maintenance plans, suggestions, and analytics — built with **FastAPI**.

In-app brand: *Royal Cable Connection Center*.

[![CI](https://github.com/aashishbharti04/cable-connection-management-system/actions/workflows/ci.yml/badge.svg)](https://github.com/aashishbharti04/cable-connection-management-system/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-24%20passing-brightgreen.svg)](tests/)

</div>

---

## Dashboard

A KPI overview with customers-by-year and rating-distribution charts, plus recent-activity feeds — in both light and dark themes.

| Light | Dark |
| :---: | :---: |
| ![Dashboard — light mode](docs/screenshots/dashboard-light.png) | ![Dashboard — dark mode](docs/screenshots/dashboard-dark.png) |

<div align="center">
  <img src="docs/screenshots/dashboard-mobile.png" alt="Dashboard — mobile layout" width="320">
  <br><em>Responsive mobile layout</em>
</div>

---

## Overview

This project began life as a **Class XII Python console project** — four near-duplicate scripts using raw `mysql.connector` queries, with SQL injection and plaintext passwords. Those original scripts are preserved untouched in [`legacy/`](legacy/) for reference.

Version **1.0.0** is a complete rewrite into a **layered, secure, server-rendered FastAPI web application**: thin routers, a service layer that owns all business logic and database access, SQLAlchemy 2.0 models, Pydantic v2 schemas, and Jinja2 templates progressively enhanced with HTMX. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full design.

## Features

- **📊 Dashboard & analytics** — KPI cards, customers-by-joining-year and rating-distribution charts, and recent-activity feeds.
- **👥 Customers** — add, list, live-search, and delete connections.
- **🛠️ Maintenance** — manage maintenance records (code, name, fees, rating).
- **💡 Suggestions** — capture and manage customer suggestions.
- **🔌 JSON API** — session-authenticated endpoints under `/api/v1` with interactive docs at `/docs` (Swagger) and `/redoc`.
- **🌗 Dark mode** — light/dark theming across the entire UI.
- **📱 Responsive & accessible** — mobile/tablet/desktop layouts, skip link, focus-visible states, ARIA attributes, loading/empty states, styled error pages, and flash toasts.
- **🔒 Secure by design** — bcrypt password hashing, signed session cookies, CSRF tokens on every state-changing form, parameterized ORM queries (no SQL injection), and a security-headers middleware.

## Tech stack

| Layer | Technology |
| --- | --- |
| Web framework | [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) |
| ORM / database | [SQLAlchemy 2.0](https://www.sqlalchemy.org/) — SQLite by default, swappable to PostgreSQL/MySQL |
| Validation / config | [Pydantic v2](https://docs.pydantic.dev/) + `pydantic-settings` |
| Templating / UI | [Jinja2](https://jinja.palletsprojects.com/) + [HTMX](https://htmx.org/) + Tailwind CSS (CDN) |
| Auth / sessions | Starlette `SessionMiddleware` + `itsdangerous`, bcrypt |
| Tooling | pytest, ruff, mypy, Docker |

## Quick start

> Requires **Python 3.10+**.

```bash
# 1. Clone
git clone https://github.com/aashishbharti04/cable-connection-management-system.git
cd cable-connection-management-system

# 2. Create a virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 3. Install (with dev extras)
pip install -e ".[dev]"

# 4. Configure
cp .env.example .env          # Windows: copy .env.example .env
# Generate a strong secret and paste it into SECRET_KEY:
python -c "import secrets; print(secrets.token_urlsafe(48))"

# 5. Seed demo data (creates user  admin / Password123)
python -m scripts.seed

# 6. Run
uvicorn app.main:app --reload
```

Then open **<http://127.0.0.1:8000>** and sign in with the demo account:

| Username | Password |
| --- | --- |
| `admin` | `Password123` |

## JSON API

Session-authenticated endpoints under `/api/v1` (each list endpoint supports `?q=` search). Interactive docs live at [`/docs`](http://127.0.0.1:8000/docs) and [`/redoc`](http://127.0.0.1:8000/redoc).

| Method | Endpoint | Auth | Description |
| --- | --- | :---: | --- |
| `GET` | `/api/v1/health` | public | Liveness probe (status + version) |
| `GET` | `/api/v1/stats` | session | Aggregate counts & KPIs |
| `GET` | `/api/v1/customers` | session | List customers (`?q=` search) |
| `GET` | `/api/v1/maintenance` | session | List maintenance records (`?q=` search) |
| `GET` | `/api/v1/suggestions` | session | List suggestions (`?q=` search) |

## Configuration

All settings are read from `.env` (see [`.env.example`](.env.example)).

| Variable | Purpose |
| --- | --- |
| `APP_NAME` | Display / brand name |
| `ENVIRONMENT` | `development` or `production` |
| `DEBUG` | Verbose errors when `true` |
| `SECRET_KEY` | Signs session cookies and CSRF tokens |
| `DATABASE_URL` | SQLAlchemy database URL |
| `SESSION_HTTPS_ONLY` | Restrict session cookie to HTTPS |
| `SESSION_MAX_AGE` | Session lifetime (seconds) |
| `HOST` / `PORT` | Bind address for the server |

**Swap the database** with a single variable — no code changes:

```bash
DATABASE_URL=sqlite:///./cable.db                                  # default, zero-config
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/cable   # PostgreSQL
DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/cable        # MySQL
```

## Testing & quality

```bash
pytest              # 24-test suite (auth, customers, maintenance, suggestions, security)
ruff check .        # lint
ruff format --check .  # formatting
mypy app            # type-check
```

The security suite includes a regression test asserting that SQL-injection input is stored **literally** rather than executed.

## Docker

```bash
docker compose up --build
```

The app starts under Uvicorn (see [`Dockerfile`](Dockerfile) and [`docker-compose.yml`](docker-compose.yml)). For production deployment notes, see [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Screenshots

<details>
<summary><strong>Landing page</strong></summary>

| Light | Dark |
| :---: | :---: |
| ![Landing — light](docs/screenshots/landing-light.png) | ![Landing — dark](docs/screenshots/landing-dark.png) |

</details>

<details>
<summary><strong>Customers</strong></summary>

| Light | Dark |
| :---: | :---: |
| ![Customers — light](docs/screenshots/customers-light.png) | ![Customers — dark](docs/screenshots/customers-dark.png) |

</details>

<details>
<summary><strong>Maintenance</strong></summary>

| Light | Dark |
| :---: | :---: |
| ![Maintenance — light](docs/screenshots/maintenance-light.png) | ![Maintenance — dark](docs/screenshots/maintenance-dark.png) |

</details>

<details>
<summary><strong>Suggestions</strong></summary>

| Light | Dark |
| :---: | :---: |
| ![Suggestions — light](docs/screenshots/suggestions-light.png) | ![Suggestions — dark](docs/screenshots/suggestions-dark.png) |

</details>

> Screenshots are regenerated with [`scripts/capture_screenshots.py`](scripts/capture_screenshots.py) (Playwright).

## Documentation

| Document | Contents |
| --- | --- |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Layered design, request lifecycle, auth/CSRF flows, trade-offs |
| [docs/API.md](docs/API.md) | JSON API reference |
| [docs/FOLDER_STRUCTURE.md](docs/FOLDER_STRUCTURE.md) | Annotated directory tree |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | Local development workflow |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Production deployment |
| [docs/USER_MANUAL.md](docs/USER_MANUAL.md) | End-user guide |
| [CHANGELOG.md](CHANGELOG.md) | Version history |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute |
| [SECURITY.md](SECURITY.md) | Security policy |

## Contributing

Contributions are welcome — please read [CONTRIBUTING.md](CONTRIBUTING.md) first. This project is open source and available for educational, learning, and community use.

## License

Released under the [MIT License](LICENSE) — © Aashish Bharti.
