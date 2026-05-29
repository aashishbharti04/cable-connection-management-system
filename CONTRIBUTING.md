# Contributing to Cable Connection Management System

First off — thank you for taking the time to contribute! This project (the **Royal Cable Connection Center** app) started life as a Class XII Python console project and grew into a real, layered FastAPI web application. Whether you're fixing a typo, squashing a bug, or shipping a whole feature, you're very welcome here.

This guide will get you from a fresh clone to an open pull request.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Setting Up Your Dev Environment](#setting-up-your-dev-environment)
- [Project Layout](#project-layout)
- [Coding Standards](#coding-standards)
- [Adding a Feature End-to-End](#adding-a-feature-end-to-end)
- [Running the Tests](#running-the-tests)
- [Commit Message Conventions](#commit-message-conventions)
- [Branch & Pull Request Workflow](#branch--pull-request-workflow)
- [Continuous Integration](#continuous-integration)
- [Questions & Contact](#questions--contact)

---

## Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold it. Please be kind, patient, and welcoming — especially to newcomers and students.

Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

---

## Setting Up Your Dev Environment

The app ships with a **zero-config SQLite default**, so you can be up and running in a couple of minutes. You only need Python **>= 3.10** (the project is developed and tested on 3.14).

```bash
# 1. Clone the repository
git clone https://github.com/aashishbharti04/cable-connection-management-system.git
cd cable-connection-management-system

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3. Install the project with dev dependencies
pip install -e ".[dev]"     # or: pip install -r requirements.txt

# 4. Create your local .env from the example
copy .env.example .env       # Windows
cp .env.example .env         # macOS/Linux

# 5. (Optional) Seed demo data
python -m scripts.seed       # creates user "admin" / "Password123"

# 6. Run the development server
uvicorn app.main:app --reload

# 7. Open the app
# http://127.0.0.1:8000
```

Once running, useful URLs:

| URL | What it is |
| --- | --- |
| `http://127.0.0.1:8000` | The web app |
| `http://127.0.0.1:8000/docs` | Swagger / OpenAPI docs |
| `http://127.0.0.1:8000/redoc` | ReDoc API docs |
| `http://127.0.0.1:8000/api/v1/health` | Public health check |

**Demo login** (only after running the seed script): `admin` / `Password123`.

### Configuration

Configuration is read from `.env` (see `.env.example`) via `pydantic-settings`. Keys include `APP_NAME`, `ENVIRONMENT`, `DEBUG`, `SECRET_KEY`, `DATABASE_URL`, `SESSION_HTTPS_ONLY`, `SESSION_MAX_AGE`, `HOST`, and `PORT`.

Generate a strong secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

The default `DATABASE_URL` is SQLite (`sqlite:///./cable.db`). You can swap to PostgreSQL (`postgresql+psycopg://...`) or MySQL (`mysql+pymysql://...`) by changing that single env var.

---

## Project Layout

The codebase follows a **layered architecture** with clear separation of concerns. Knowing where things live makes contributing much easier.

```text
app/
├── config.py          # Settings (pydantic-settings, reads .env)
├── database.py        # engine, SessionLocal, Base, get_db, init_db()
├── security.py        # bcrypt hash/verify, CSRF token generate/validate
├── constants.py       # contact/social/footer metadata
├── dependencies.py    # get_current_user, require_user, verify_csrf,
│                      #   ensure_csrf_token, login_user, logout_user
├── web.py             # Jinja2Templates setup, flash messages, render() helper
├── main.py            # create_app() factory, middleware, routers,
│                      #   lifespan (init_db on startup), error handlers
├── models/            # SQLAlchemy models: User, Customer,
│                      #   MaintenanceRecord, Suggestion
├── schemas/           # Pydantic schemas (validation + JSON API output)
├── services/          # Business logic + ALL DB access:
│                      #   auth.py, customer.py, maintenance.py,
│                      #   suggestion.py, analytics.py, exceptions.py
├── routers/           # dashboard.py, auth.py, customers.py,
│                      #   maintenance.py, suggestions.py, api.py
├── templates/         # Jinja2 server-rendered templates
└── static/            # CSS/JS/assets (app/static/css/styles.css)

tests/                 # pytest suite (test_auth, test_customers,
                       #   test_maintenance, test_suggestions, test_security)
scripts/               # seed.py (demo data), capture_screenshots.py (Playwright)
legacy/                # The 4 original Class XII console scripts, preserved untouched
```

> **Note:** The `legacy/` folder contains the original four console scripts and is kept **untouched** for historical reference. Please do not modify or "fix" files there — they exist to show where the project came from.

### Tech stack at a glance

- **FastAPI** + **Uvicorn** (ASGI)
- **SQLAlchemy 2.0** ORM, DB selected via `DATABASE_URL`
- **Pydantic v2** + **pydantic-settings**
- **Jinja2** templates + **HTMX** (progressive enhancement, live search) + **Tailwind CSS** (CDN) + a hand-written design-system stylesheet, with light/dark theming
- **Auth:** signed session cookies (Starlette `SessionMiddleware` + `itsdangerous`), **bcrypt** password hashing, **CSRF tokens** on every state-changing form, login **by username**
- **Security headers** middleware (CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`)

---

## Coding Standards

We keep the bar high but the rules simple. All of the following must pass before a PR can be merged:

```bash
ruff check .     # lint
ruff format .    # formatting
mypy app         # type checking
pytest           # tests
```

Concretely:

1. **`ruff check .` and `ruff format .` must pass.** Run `ruff format .` to auto-format and `ruff check .` to catch lint issues before committing.
2. **Use type hints.** All new functions and methods should be fully type-annotated. Keep `mypy app` clean.
3. **Respect the layered architecture.** This is the most important rule:
   - **Put all database access in `app/services/`, never in `app/routers/`.** Routers handle HTTP concerns (request parsing, auth dependencies, rendering, redirects) and delegate to services for business logic and persistence.
   - Models live in `app/models/`, validation/serialization schemas in `app/schemas/`.
   - Raise domain errors from the service layer using the exceptions in `app/services/exceptions.py` (`ServiceError`, `DuplicateError`, `NotFoundError`, `AuthError`) and let routers translate them into responses.
4. **Security is not optional.** Never reintroduce the patterns the project was built to eliminate: no raw string-formatted SQL (use the ORM), no plaintext passwords (use `app/security.py`), and keep CSRF protection on every state-changing form.

---

## Adding a Feature End-to-End

To keep the architecture consistent, build features in this order — each layer building on the last:

1. **Model** — add or extend a SQLAlchemy model in `app/models/`.
2. **Schema** — add Pydantic schema(s) in `app/schemas/` for validation and JSON API output.
3. **Service** — implement the business logic and **all DB access** in `app/services/`. Raise the appropriate exception (`DuplicateError`, `NotFoundError`, etc.) on error paths.
4. **Router** — wire up the HTTP endpoint(s) in `app/routers/`, using dependencies (`require_user`, `verify_csrf`, `get_db`) and calling into your service. Keep routers thin.
5. **Template** — add or update the Jinja2 template(s) in `app/templates/` (and any styles in `app/static/css/styles.css`). Use HTMX where progressive enhancement helps.
6. **Test** — add a test in `tests/` covering the new behavior, including any relevant security checks.

If your feature exposes data over the JSON API, remember the API lives in `app/routers/api.py` and is session-authenticated (it shares the web login).

---

## Running the Tests

The project has a **24-test pytest suite** under `tests/`. Run it with:

```bash
pytest
```

The suite covers:

| Test file | Area |
| --- | --- |
| `test_auth` | Authentication / login / sessions |
| `test_customers` | Customer CRUD |
| `test_maintenance` | Maintenance record CRUD |
| `test_suggestions` | Suggestion CRUD |
| `test_security` | Security behaviors (includes a test asserting SQL injection input is stored literally) |

Please **add tests for any new behavior** and make sure the full suite passes locally before opening a PR.

---

## Commit Message Conventions

We use [**Conventional Commits**](https://www.conventionalcommits.org/). This keeps history readable and makes changelogs easy.

Format:

```text
<type>(<optional scope>): <short description>
```

Common types:

| Type | Use for |
| --- | --- |
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `style` | Formatting / no logic change |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `test` | Adding or fixing tests |
| `chore` | Build, tooling, or maintenance tasks |

Examples:

```text
feat(customers): add CSV export to customer list
fix(auth): reject login when CSRF token is missing
docs: clarify local setup steps in README
test(security): assert injection payload is stored literally
```

Keep the subject line concise and in the imperative mood ("add", not "added").

---

## Branch & Pull Request Workflow

1. **Fork** the repository and clone your fork (or create a branch if you have write access).
2. **Create a descriptive branch** off the default branch, e.g.:
   ```bash
   git checkout -b feat/customer-csv-export
   ```
3. **Make your changes** following the coding standards and the end-to-end feature flow above.
4. **Run the quality gate locally** before pushing:
   ```bash
   ruff check .
   ruff format .
   mypy app
   pytest
   ```
5. **Commit** using Conventional Commits, then **push** your branch.
6. **Open a pull request** against the default branch. Please:
   - Describe what changed and why.
   - Reference any related issues.
   - Note any user-facing or config changes.
   - Keep PRs focused — one logical change per PR is easiest to review.

A maintainer will review your PR. Friendly, iterative feedback is part of the process — don't be discouraged by review comments!

---

## Continuous Integration

Every pull request runs **CI**, which performs three checks:

- **Lint** (`ruff check` + `ruff format`)
- **Test** (`pytest`)
- **Build**

All three must be green before a PR can be merged. Running the quality commands locally before pushing is the quickest way to keep CI happy.

---

## Questions & Contact

If you're stuck, unsure where something belongs, or just want to say hi, reach out:

- **Email:** [aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com)
- **GitHub:** https://github.com/aashishbharti04
- **LinkedIn:** https://in.linkedin.com/in/aashana1012
- **YouTube:** https://www.youtube.com/@CodeWithAsur
- **Instagram:** https://www.instagram.com/asurwave1012

This project is released under the **MIT License**. By contributing, you agree that your contributions will be licensed under the same terms.

Thanks again for contributing — happy hacking! 🚀
