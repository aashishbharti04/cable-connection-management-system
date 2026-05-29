# Changelog

All notable changes to **Cable Connection Management System** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

_Nothing yet. Track upcoming changes here._

## [1.0.0] - 2026-05-29

Complete rewrite of the project. The application began as a Class XII Python console
project — four near-duplicate scripts using raw `mysql.connector` queries with SQL
injection and plaintext passwords. Those original scripts are preserved untouched in
the `legacy/` folder for reference. Version 1.0.0 replaces them with a layered FastAPI
web application ("Royal Cable Connection Center").

### Added

- **Web UI** — server-rendered Jinja2 templates with HTMX for progressive enhancement
  and live search, Tailwind CSS via CDN, and a hand-written design-system stylesheet
  (`app/static/css/styles.css`).
- **Dashboard & analytics** — KPI cards, customers-by-year and rating-distribution bar
  charts, and a recent-activity feed (`app/services/analytics.py`,
  `app/routers/dashboard.py`).
- **Authentication with sessions** — signed session cookies (Starlette
  `SessionMiddleware` + `itsdangerous`), login by **username**, and CSRF tokens on
  every state-changing form (`app/services/auth.py`, `app/dependencies.py`).
- **CRUD for customers** — add, list, search, and delete connections.
- **CRUD for maintenance** — manage maintenance records (code, name, fees, rating).
- **CRUD for suggestions** — capture and manage customer suggestions.
- **JSON API** — session-authenticated endpoints under `/api/v1`: public
  `GET /api/v1/health`, plus `/api/v1/stats`, `/api/v1/customers`,
  `/api/v1/maintenance`, and `/api/v1/suggestions` (each supports `?q=` search).
  Interactive docs at `/docs` (Swagger) and `/redoc` (`app/routers/api.py`).
- **Dark mode** — light/dark theming across the UI.
- **Responsive & accessible design** — mobile, tablet, and desktop layouts with a skip
  link, focus-visible states, ARIA attributes, loading states, skeletons, empty states,
  styled error pages, and flash toasts.
- **Tests** — a 24-test pytest suite covering auth, customers, maintenance,
  suggestions, and security (including a test asserting SQL-injection input is stored
  literally).
- **CI** — automated quality checks (`pytest`, `ruff check .`, `ruff format .`,
  `mypy app`).
- **Docker** — `Dockerfile` and `docker-compose.yml` for containerized deployment
  running Uvicorn.
- **Tooling scripts** — `scripts/seed.py` (idempotent demo-data seeder; creates user
  `admin` / `Password123`) and `scripts/capture_screenshots.py` (Playwright
  screenshots).

### Changed

- **Architecture** — moved from flat, duplicated console scripts to a layered FastAPI
  application with clear separation of concerns: config, database, security,
  models, schemas, services, dependencies, routers, and templates
  (`app/config.py`, `app/database.py`, `app/security.py`, `app/models/`,
  `app/schemas/`, `app/services/`, `app/routers/`, `app/main.py`).
- **Database** — replaced direct MySQL access via `mysql.connector` with the
  SQLAlchemy 2.0 ORM. The database is now configured through a single `DATABASE_URL`
  env var; the default is zero-config **SQLite** (`sqlite:///./cable.db`), and the app
  remains swappable to PostgreSQL or MySQL by changing one variable.
- **Interface** — replaced the interactive console menus with a browser-based web app
  served by Uvicorn (`uvicorn app.main:app --reload`, default
  <http://127.0.0.1:8000>).
- **Configuration** — replaced in-script constants with Pydantic v2 + `pydantic-settings`
  reading from `.env` (see `.env.example`).

### Fixed

- **Idempotent schema creation** — tables are created on startup via `init_db()` during
  the application lifespan, so repeated starts no longer fail or duplicate setup.

### Security

- **SQL injection eliminated** — all database access goes through the SQLAlchemy ORM
  instead of raw, string-interpolated SQL. A regression test verifies injection input
  is stored as a literal value.
- **Password hashing** — plaintext passwords replaced with **bcrypt** hashing
  (`app/security.py`).
- **Secrets via environment** — hardcoded credentials removed; `SECRET_KEY`,
  `DATABASE_URL`, and related settings now come from environment variables. Generate a
  secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- **CSRF protection** — CSRF tokens are required on every state-changing form.
- **Security headers middleware** — Content-Security-Policy, `X-Frame-Options: DENY`,
  `X-Content-Type-Options: nosniff`, and a `Referrer-Policy`.

[Unreleased]: https://github.com/aashishbharti04/cable-connection-management-system/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/aashishbharti04/cable-connection-management-system/releases/tag/v1.0.0
