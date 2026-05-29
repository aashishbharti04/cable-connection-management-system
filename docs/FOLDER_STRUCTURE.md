# Folder Structure

This document describes the layout of the **Cable Connection Management System** repository. The project is a layered FastAPI application (a refactor of a Class XII Python console project) that separates configuration, data models, schemas, business logic, routing, and presentation.

Paths are written with forward slashes throughout.

## Directory Tree

```text
cable-connection-management-system/
├── app/                          # Application package (all runtime code)
│   ├── __init__.py               # Marks app/ as a Python package
│   ├── main.py                   # create_app() factory: middleware, routers, lifespan (init_db on startup), custom 404/403/500 handlers
│   ├── config.py                 # Settings via pydantic-settings; reads environment / .env
│   ├── database.py               # SQLAlchemy engine, SessionLocal, Base, get_db dependency, init_db()
│   ├── security.py               # bcrypt password hash/verify; CSRF token generate/validate
│   ├── constants.py              # Contact, social, and footer metadata
│   ├── dependencies.py           # get_current_user, require_user, verify_csrf, ensure_csrf_token, login_user, logout_user
│   ├── web.py                    # Jinja2Templates setup, flash messages, render() helper
│   │
│   ├── models/                   # SQLAlchemy 2.0 ORM models
│   │   ├── __init__.py           # Exposes the model classes
│   │   ├── user.py               # User(id, username unique, password_hash, created_at)
│   │   ├── customer.py           # Customer(id, code unique, name, phone, start_year, address, created_at)
│   │   ├── maintenance.py        # MaintenanceRecord(id, code unique, name, fees, rating, created_at)
│   │   └── suggestion.py         # Suggestion(id, code unique, name, message, created_at)
│   │
│   ├── schemas/                  # Pydantic v2 schemas (input validation + JSON API output)
│   │   ├── __init__.py           # Exposes the schema classes
│   │   ├── customer.py           # Customer request/response schemas
│   │   ├── maintenance.py        # Maintenance request/response schemas
│   │   └── suggestion.py         # Suggestion request/response schemas
│   │
│   ├── services/                 # Business logic + all database access (no DB calls in routers)
│   │   ├── __init__.py           # Exposes the service functions
│   │   ├── auth.py               # User registration / authentication logic
│   │   ├── customer.py           # Customer create/list/search/delete logic
│   │   ├── maintenance.py        # Maintenance record logic
│   │   ├── suggestion.py         # Suggestion logic
│   │   ├── analytics.py          # KPI aggregation, customers-by-year, rating distribution, recent activity
│   │   └── exceptions.py         # ServiceError, DuplicateError, NotFoundError, AuthError
│   │
│   ├── routers/                  # FastAPI routers (HTTP layer, delegates to services)
│   │   ├── __init__.py           # Exposes / registers the routers
│   │   ├── dashboard.py          # Landing page and /dashboard analytics view
│   │   ├── auth.py               # Login / logout / registration routes
│   │   ├── customers.py          # Customer web pages (CRUD + search)
│   │   ├── maintenance.py        # Maintenance web pages (CRUD)
│   │   ├── suggestions.py        # Suggestion web pages (CRUD)
│   │   └── api.py                # Session-authenticated JSON API (/api/v1/*)
│   │
│   ├── templates/                # Jinja2 server-rendered templates (HTMX-enhanced)
│   │   ├── base.html             # Root layout: head, nav, footer, theme + HTMX wiring
│   │   ├── partials/             # Reusable fragments (rows, cards, HTMX swap targets)
│   │   ├── auth/                 # Login / registration templates
│   │   ├── dashboard/            # Landing page and analytics dashboard templates
│   │   ├── customers/            # Customer list / form templates
│   │   ├── maintenance/          # Maintenance list / form templates
│   │   ├── suggestions/          # Suggestion list / form templates
│   │   └── errors/               # Styled 404 / 403 / 500 error pages
│   │
│   └── static/                   # Static assets served by the app
│       ├── css/                  # styles.css — hand-written design system, light/dark theming
│       ├── js/                   # Progressive-enhancement scripts (theme toggle, UI helpers)
│       └── img/                  # Logos, icons, and other images
│
├── tests/                        # pytest suite (24 tests)
│   ├── test_auth.py              # Authentication and session tests
│   ├── test_customers.py         # Customer CRUD / search tests
│   ├── test_maintenance.py       # Maintenance CRUD tests
│   ├── test_suggestions.py       # Suggestion CRUD tests
│   └── test_security.py          # CSRF, headers, and "SQL injection is stored literally" test
│
├── scripts/                      # Operational / developer scripts
│   ├── seed.py                   # Idempotent demo data seeder (creates user admin / Password123)
│   └── capture_screenshots.py    # Playwright script that captures UI screenshots
│
├── docs/                         # Project documentation
│   ├── FOLDER_STRUCTURE.md       # This file — annotated directory tree
│   └── screenshots/              # Generated UI screenshots referenced by the docs
│
├── legacy/                       # Original Class XII console scripts, preserved untouched
│
├── .github/                      # GitHub repository configuration
│   ├── workflows/                # CI workflows (lint, type-check, tests)
│   ├── ISSUE_TEMPLATE/           # Issue templates for bug reports / feature requests
│   └── PULL_REQUEST_TEMPLATE.md  # Default pull request description template
│
├── pyproject.toml                # Project metadata, dependencies, and tool config (ruff, mypy, pytest)
├── requirements.txt              # Pinned dependency list (alternative to pip install -e ".[dev]")
├── .env.example                  # Sample environment configuration to copy to .env
├── .gitignore                    # Files and directories excluded from version control
├── Dockerfile                    # Container image definition (runs uvicorn)
├── docker-compose.yml            # Local / deployment orchestration
├── README.md                     # Project overview, setup, and usage
└── LICENSE                       # MIT License (Aashish Bharti)
```

## Layer Overview

The package is organized so that each layer has a single responsibility:

| Layer | Location | Responsibility |
| --- | --- | --- |
| Configuration | `app/config.py`, `app/constants.py` | Settings from `.env` and static metadata |
| Persistence | `app/database.py`, `app/models/` | Engine/session wiring and ORM models |
| Validation | `app/schemas/` | Pydantic input validation and JSON output |
| Business logic | `app/services/` | All domain rules and database access |
| HTTP | `app/routers/`, `app/dependencies.py` | Request handling, auth, CSRF |
| Presentation | `app/templates/`, `app/static/`, `app/web.py` | Server-rendered UI and assets |
| Composition | `app/main.py` | App factory, middleware, lifespan, error handlers |

Routers never touch the database directly; they call functions in `app/services/`, which raise the typed errors defined in `app/services/exceptions.py`.

## Naming Conventions

- **Modules and packages** use lowercase `snake_case` (for example `customer.py`, `app/services/`).
- **Singular domain names**: model and service modules are named after a single entity (`customer.py`, `maintenance.py`, `suggestion.py`), while their directories are plural (`models/`, `schemas/`, `services/`, `routers/`).
- **Mirrored structure**: each domain has a matching module across the `models/`, `schemas/`, `services/`, and `routers/` layers, plus a matching folder under `templates/`, so the same name traces cleanly through every layer.
- **Classes** use `PascalCase` (for example `Customer`, `MaintenanceRecord`, `Suggestion`, `ServiceError`).
- **Functions and variables** use `snake_case` (for example `get_current_user`, `require_user`, `init_db`).
- **Tests** live in `tests/` and follow the `test_<domain>.py` pattern (for example `test_customers.py`); test functions are prefixed with `test_`.
- **Templates** are grouped by domain folder under `app/templates/`; shared fragments live in `templates/partials/` and reusable layout in `base.html`.
- **Environment variables** use `UPPER_SNAKE_CASE` (for example `DATABASE_URL`, `SECRET_KEY`, `SESSION_HTTPS_ONLY`); the template file is `.env.example` and the active file is `.env` (ignored by git).
- **API routes** are versioned under the `/api/v1/` prefix and named after their resource (`/api/v1/customers`, `/api/v1/maintenance`, `/api/v1/suggestions`).
