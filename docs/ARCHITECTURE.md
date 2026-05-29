# Architecture

This document describes the architecture of the **Cable Connection Management System**
(in-app brand: *Royal Cable Connection Center*) — a FastAPI web application that began
life as a Class XII Python console project and was refactored into a layered,
secure, server-rendered web app.

> The four original console scripts are preserved untouched in `legacy/` for
> historical reference. The architecture below describes the modern application
> under `app/`.

---

## 1. High-level overview

The application is a classic **server-rendered web app with progressive
enhancement**. The server owns rendering: it produces complete HTML pages with
Jinja2, and HTMX adds small interactive touches (such as live search) on top
without requiring a separate front-end build or client-side framework.

The codebase follows a **layered design with strict separation of concerns**:

| Concern                     | Where it lives        |
| --------------------------- | --------------------- |
| Configuration               | `app/config.py`       |
| Persistence / ORM wiring    | `app/database.py`     |
| Security primitives         | `app/security.py`     |
| Data models (tables)        | `app/models/`         |
| Validation / API I/O shapes | `app/schemas/`        |
| Business logic + DB access  | `app/services/`       |
| Request-scoped helpers      | `app/dependencies.py` |
| Templating helpers          | `app/web.py`          |
| HTTP routing                | `app/routers/`        |
| App assembly                | `app/main.py`         |
| UI                          | `app/templates/`, `app/static/` |

The guiding rule: **routers stay thin, services hold the logic, and all database
access goes through the service layer.** Models describe the schema, schemas
describe the boundary, and nothing leaks across those lines.

---

## 2. Layered design & request lifecycle

A request flows top-to-bottom through the layers and a response flows back up:

```
Browser
   │  HTTP request (GET/POST, cookies, form data)
   ▼
┌─────────────────────────────────────────────────────────┐
│ Middleware                                                │
│   • SessionMiddleware (signed cookie, itsdangerous)       │
│   • Security headers (CSP, X-Frame-Options, etc.)         │
└─────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────┐
│ Router  (app/routers/*)                                   │
│   • parse path/query/form                                 │
│   • resolve dependencies: get_current_user, require_user, │
│     verify_csrf, get_db                                    │
└─────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────┐
│ Service  (app/services/*)                                 │
│   • business logic                                        │
│   • raises ServiceError / DuplicateError /                │
│     NotFoundError / AuthError                              │
└─────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────┐
│ SQLAlchemy 2.0 ORM  (app/models/*, SessionLocal)          │
└─────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────┐
│ Database  (SQLite by default; Postgres / MySQL via URL)   │
└─────────────────────────────────────────────────────────┘
   │  rows / ORM objects
   ▼
┌─────────────────────────────────────────────────────────┐
│ Render                                                    │
│   • HTML: Jinja2 template via app/web.py render()         │
│   • JSON: Pydantic schema (app/routers/api.py)            │
└─────────────────────────────────────────────────────────┘
   │
   ▼
Browser  (HTML page / HTMX fragment / JSON, + security headers)
```

### Lifecycle, step by step

1. **Browser → Middleware.** The request first hits the middleware stack.
   `SessionMiddleware` (Starlette + `itsdangerous`) reads and verifies the signed
   session cookie, exposing `request.session`. The security-headers middleware
   prepares to stamp every response with CSP, `X-Frame-Options: DENY`,
   `X-Content-Type-Options: nosniff`, and `Referrer-Policy`.
2. **Middleware → Router.** FastAPI matches the path to a route in `app/routers/`.
   Route dependencies resolve here: a database session via `get_db`, the current
   user via `get_current_user` / `require_user`, and — for state-changing
   requests — CSRF validation via `verify_csrf`.
3. **Router → Service.** The router calls into `app/services/`, passing the DB
   session and validated inputs. The service contains the actual business logic
   and is the only layer that touches the database.
4. **Service → SQLAlchemy → DB.** The service uses SQLAlchemy 2.0 models to query
   or mutate rows. The configured database (SQLite by default) executes the work.
5. **DB → Render.** Results bubble back as ORM objects. For HTML routes,
   `app/web.py`'s `render()` helper renders a Jinja2 template (optionally with
   flash messages). For API routes, results are serialized through Pydantic
   schemas to JSON.
6. **Render → Browser.** The response travels back out through the middleware,
   which attaches the security headers (and refreshes the session cookie if it
   changed), and is returned to the browser.

---

## 3. Module responsibilities

### Core infrastructure

- **`app/config.py`** — `Settings` built on `pydantic-settings`, reading values
  from `.env`. Centralizes all configuration (see [§9](#9-configuration)).
- **`app/database.py`** — Creates the SQLAlchemy `engine` from `DATABASE_URL`,
  the `SessionLocal` factory, the declarative `Base`, the `get_db` dependency
  (request-scoped session), and `init_db()` (creates tables on startup).
- **`app/security.py`** — Security primitives: bcrypt password hashing and
  verification, and CSRF token generation and validation.
- **`app/constants.py`** — Static contact, social, and footer metadata used in
  the UI.

### Domain layers

- **`app/models/`** — SQLAlchemy 2.0 ORM models: `User`, `Customer`,
  `MaintenanceRecord`, `Suggestion`. These define the database tables (see
  [§4](#4-data-model)).
- **`app/schemas/`** — Pydantic v2 schemas for input validation and JSON API
  output shaping. The boundary contract between the outside world and the app.
- **`app/services/`** — Business logic and **all** database access:
  - `auth.py` — registration, login lookup, password verification.
  - `customer.py` — customer create/list/search/delete.
  - `maintenance.py` — maintenance record operations.
  - `suggestion.py` — suggestion operations.
  - `analytics.py` — KPI aggregation, customers-by-year and
    rating-distribution data, recent activity.
  - `exceptions.py` — the domain error hierarchy: `ServiceError` and its
    subclasses `DuplicateError`, `NotFoundError`, `AuthError`.

### Request handling & presentation

- **`app/dependencies.py`** — Request-scoped helpers used by routers:
  `get_current_user`, `require_user` (enforces login), `verify_csrf`,
  `ensure_csrf_token`, `login_user`, `logout_user`.
- **`app/web.py`** — `Jinja2Templates` setup, flash-message handling, and the
  `render()` helper that routers use to return HTML.
- **`app/routers/`** — HTTP entry points, kept thin:
  - `dashboard.py` — landing page and `/dashboard` (analytics overview).
  - `auth.py` — login / logout / registration flows.
  - `customers.py` — customer pages and actions.
  - `maintenance.py` — maintenance pages and actions.
  - `suggestions.py` — suggestion pages and actions.
  - `api.py` — the JSON API (`/api/v1/...`).
- **`app/main.py`** — The `create_app()` application factory. Wires up
  middleware, mounts routers, defines the lifespan handler (calls `init_db()` on
  startup), and registers custom error handlers (404 / 403 / 500 pages).
- **`app/templates/` and `app/static/`** — Jinja2 templates and static assets
  (including the hand-written design-system CSS at `app/static/css/styles.css`).

### Supporting code

- **`tests/`** — pytest suite (24 tests): `test_auth`, `test_customers`,
  `test_maintenance`, `test_suggestions`, `test_security` (the last includes a
  test asserting that a SQL-injection attempt is stored literally rather than
  executed).
- **`scripts/seed.py`** — Idempotent demo-data seeder (creates user
  `admin` / `Password123`).
- **`scripts/capture_screenshots.py`** — Playwright-based screenshot capture.

---

## 4. Data model

Four tables, defined as SQLAlchemy models in `app/models/`:

### `User`

| Field           | Notes               |
| --------------- | ------------------- |
| `id`            | Primary key         |
| `username`      | Unique              |
| `password_hash` | bcrypt hash         |
| `created_at`    | Timestamp           |

### `Customer`

| Field        | Notes        |
| ------------ | ------------ |
| `id`         | Primary key  |
| `code`       | Unique       |
| `name`       |              |
| `phone`      |              |
| `start_year` |              |
| `address`    |              |
| `created_at` | Timestamp    |

### `MaintenanceRecord`

| Field        | Notes        |
| ------------ | ------------ |
| `id`         | Primary key  |
| `code`       | Unique       |
| `name`       |              |
| `fees`       |              |
| `rating`     |              |
| `created_at` | Timestamp    |

### `Suggestion`

| Field        | Notes        |
| ------------ | ------------ |
| `id`         | Primary key  |
| `code`       | Unique       |
| `name`       |              |
| `message`    |              |
| `created_at` | Timestamp    |

### Relationships

The domain entities are intentionally simple and largely independent. `User`
represents an authenticated operator of the system, while `Customer`,
`MaintenanceRecord`, and `Suggestion` are the business records the operator
manages. Each business record is uniquely identified by both its `id` (surrogate
primary key) and a human-facing `code` (unique business key), which is what
search and lookups key off of. This flat model mirrors the original console
project's data while adding uniqueness constraints and timestamps that the
original lacked.

---

## 5. Authentication & session flow

Authentication is **cookie-session based** and built from standard, audited
pieces rather than a bespoke scheme.

- **Login is by username** — a deliberate correction of the original console
  project, which authenticated *by password* (looking users up by their
  password value).
- **Passwords are hashed with bcrypt** (`app/security.py`) and never stored in
  plaintext — another correction of the original, which stored plaintext
  passwords.
- **Sessions are signed cookies** via Starlette's `SessionMiddleware` backed by
  `itsdangerous`, keyed off `SECRET_KEY`.

### Flow

```
1. GET  /login                → render login form (with a CSRF token)
2. POST /login                → verify_csrf
                              → auth service: look up by username
                              → bcrypt verify(password, password_hash)
                              → on success: login_user() writes user identity
                                into request.session (signed cookie)
                              → redirect to /dashboard
3. Subsequent requests        → SessionMiddleware verifies the signed cookie
                              → get_current_user reads the session
                              → require_user gates protected routes
                                (anonymous users are redirected/denied)
4. POST /logout               → logout_user() clears the session
```

`login_user`, `logout_user`, `get_current_user`, and `require_user` all live in
`app/dependencies.py`. Session behavior is tunable via `SESSION_HTTPS_ONLY` and
`SESSION_MAX_AGE` (see [§9](#9-configuration)).

---

## 6. CSRF flow

Because the app uses cookie-based sessions, every **state-changing form** is
protected against cross-site request forgery.

```
Rendering a form (GET):
   ensure_csrf_token  →  generates/stores a token, injected into the template
                         as a hidden field

Submitting a form (POST/PUT/DELETE):
   verify_csrf        →  compares the submitted token against the expected one
                         (app/security.py validate)
                      →  on mismatch: request is rejected (403)
```

- `ensure_csrf_token` and `verify_csrf` live in `app/dependencies.py`; the
  underlying token generation and validation live in `app/security.py`.
- The JSON API under `/api/v1/` is read-only (`GET`) and session-authenticated,
  so CSRF protection is concentrated on the HTML form routes that actually mutate
  state.

---

## 7. Error-handling strategy

Errors are handled in two complementary layers:

1. **Domain errors (services).** The service layer raises typed exceptions from
   `app/services/exceptions.py`:

   | Exception        | Meaning                                  |
   | ---------------- | ---------------------------------------- |
   | `ServiceError`   | Base class for all domain errors         |
   | `DuplicateError` | A unique constraint would be violated    |
   | `NotFoundError`  | A requested record does not exist        |
   | `AuthError`      | Authentication / authorization failure   |

   Routers translate these into appropriate user feedback (e.g. a flash toast on
   a form, or the correct HTTP status).

2. **HTTP error pages (app).** `app/main.py` registers custom handlers that
   render **styled 404, 403, and 500 pages** instead of raw stack traces or
   plain framework defaults, keeping the experience consistent with the rest of
   the UI.

In development, `DEBUG=true` surfaces more detail; in production, `DEBUG=false`
ensures internal errors are not leaked to users.

---

## 8. HTMX progressive-enhancement approach

The UI is **server-rendered first**. Every page works as plain HTML — full-page
navigation, standard form `POST`s, and server-side validation all function
without JavaScript.

**HTMX layers enhancement on top of that baseline:**

- The server remains the single source of truth and renders all markup.
- HTMX issues background requests and swaps in **HTML fragments** returned by the
  same routers — for example, **live search** that updates a list as you type,
  without a full page reload.
- Because responses are HTML, the same endpoints serve both the no-JS path and
  the enhanced path; there is no parallel JSON contract to maintain for the UI.

This is paired with UX details that make the enhancement feel polished: loading
states, skeletons, empty states, light/dark theming, and accessible markup (skip
link, `focus-visible`, ARIA).

### Why server-rendered + HTMX instead of a SPA?

| Trade-off            | Server-rendered + HTMX (chosen)                          | SPA alternative                          |
| -------------------- | -------------------------------------------------------- | ---------------------------------------- |
| Build tooling        | None — no bundler, no front-end build step               | Requires a JS toolchain and build        |
| Source of truth      | One: the server renders everything                       | Split between client and server          |
| Works without JS     | Yes (progressive enhancement)                            | Typically no                             |
| Complexity           | Low; fits a single-author, education-rooted project      | Higher; more moving parts                |
| Interactivity        | Targeted (live search, fragment swaps)                   | Rich, but at the cost of the above       |

For an application of this scope, server-rendering plus HTMX delivers a modern,
responsive feel while keeping the codebase small, approachable, and free of a
front-end build pipeline.

---

## 9. Configuration

All configuration is read from `.env` by `app/config.py` (`pydantic-settings`).
See `.env.example` for the template.

| Variable             | Purpose                                            |
| -------------------- | -------------------------------------------------- |
| `APP_NAME`           | Display name                                       |
| `ENVIRONMENT`        | `development` or `production`                      |
| `DEBUG`              | Verbose errors when `true`                         |
| `SECRET_KEY`         | Signs session cookies and CSRF tokens              |
| `DATABASE_URL`       | SQLAlchemy database URL                            |
| `SESSION_HTTPS_ONLY` | Restrict session cookie to HTTPS                   |
| `SESSION_MAX_AGE`    | Session lifetime                                   |
| `HOST` / `PORT`      | Bind address for the server                        |

Generate a strong secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

---

## 10. Swapping the database

The database is selected entirely by the `DATABASE_URL` environment variable. The
engine in `app/database.py` is built from this URL, so changing databases is a
**one-variable** change with no code edits.

```bash
# Default — SQLite, zero-config
DATABASE_URL=sqlite:///./cable.db

# PostgreSQL
DATABASE_URL=postgresql+psycopg://user:password@host:5432/cable

# MySQL
DATABASE_URL=mysql+pymysql://user:password@host:3306/cable
```

On startup, the lifespan handler in `app/main.py` calls `init_db()`, which
creates the tables against whichever database the URL points to.

### Why SQLite by default?

- **Zero configuration.** A fresh clone runs immediately — no database server to
  install, provision, or connect to. This matches the project's origins as an
  educational refactor where a frictionless first run matters.
- **Portability.** The database is a single file (`cable.db`).

The trade-off is that SQLite is not the right fit for concurrent, multi-process
production workloads. Because the only coupling point is the SQLAlchemy URL, the
production recommendation is simply to point `DATABASE_URL` at PostgreSQL — no
application changes required.

---

## 11. Notable design decisions & trade-offs

- **Layered separation of concerns.** Routers are thin, services own logic and
  all DB access, models describe tables, schemas describe boundaries. This keeps
  business logic testable in isolation and prevents persistence details from
  leaking into HTTP handlers.
- **Server-rendered + HTMX over a SPA.** See [§8](#8-htmx-progressive-enhancement-approach):
  modern UX without a front-end build, with the server as the single source of
  truth.
- **SQLite by default, swappable via one env var.** See [§10](#10-swapping-the-database):
  zero-config local development, Postgres for production.
- **Tailwind via CDN + a hand-written design system.** Styling combines Tailwind
  CSS loaded from a CDN with a hand-written design-system stylesheet
  (`app/static/css/styles.css`) that provides light/dark theming. *Trade-off:*
  the CDN keeps the project build-free and easy to run, at the cost of a runtime
  dependency on an external resource — a reasonable choice for a project that
  prioritizes a frictionless setup over offline/locked-down asset pipelines.
- **Security as a first-class concern.** The refactor specifically corrected the
  original console project's flaws: parameterized ORM queries (no SQL injection —
  there is even a test asserting injection input is stored literally), bcrypt
  password hashing (no plaintext), login by username (not by password), CSRF
  tokens on state-changing forms, and a security-headers middleware (CSP,
  `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`).

---

*Cable Connection Management System — v1.0.0. MIT License. Author: Aashish Bharti
&lt;aashish@marketdoctorsonline.com&gt;.*
