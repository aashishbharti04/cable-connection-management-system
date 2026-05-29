# Deployment Guide

This document describes how to deploy the **Cable Connection Management System**
(in-app brand: *Royal Cable Connection Center*) — a FastAPI + Uvicorn
application backed by SQLAlchemy 2.0.

The app is a standard ASGI application, so it runs anywhere that can run
Python 3.10+ or a Docker container: a VPS, Render, Railway, Fly.io, or any
other ASGI-capable host.

- [Local run (recap)](#local-run-recap)
- [Docker](#docker)
- [Environment variables](#environment-variables)
- [Production checklist](#production-checklist)
- [Switching database engines](#switching-database-engines)
- [Platform notes](#platform-notes)
- [Optional hardening: compiling Tailwind](#optional-hardening-compiling-tailwind)

---

## Local run (recap)

For full local development instructions see the project `README.md`. The short
version:

```bash
git clone https://github.com/aashishbharti04/cable-connection-management-system.git
cd cable-connection-management-system
python -m venv .venv
# Windows: .venv\Scripts\activate   |  macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"     # or: pip install -r requirements.txt
copy .env.example .env       # Windows  |  cp .env.example .env on macOS/Linux
python -m scripts.seed       # optional demo data; creates user admin / Password123
uvicorn app.main:app --reload
# open http://127.0.0.1:8000
```

The default configuration uses a zero-config SQLite database
(`sqlite:///./cable.db`), so the app runs with no external services. The
sections below cover containerized and production deployments.

---

## Docker

A `Dockerfile` and a `docker-compose.yml` are included in the repository root.
The container runs the app with Uvicorn.

### Build & run with Docker

```bash
# Build the image
docker build -t cable-app .

# Run it, passing your environment from a local .env file
docker run -p 8000:8000 --env-file .env cable-app
```

The app is then available at `http://127.0.0.1:8000`.

> [!NOTE]
> The container listens on port `8000`. If you run inside Docker, make sure your
> `.env` does not pin `HOST` to `127.0.0.1` for the in-container server — bind to
> `0.0.0.0` so the port mapping is reachable from the host (the production
> Uvicorn command below already does this with `--host 0.0.0.0`).

### Run with Docker Compose

```bash
docker compose up
```

Use `docker compose up -d` to run detached, and `docker compose down` to stop.
Compose is the easiest way to run the app together with a persistent database
(for example PostgreSQL) as a second service.

> [!IMPORTANT]
> The default SQLite database lives inside the container's filesystem and is
> **lost when the container is removed**. For any real deployment, use a
> persistent `DATABASE_URL` (see [Switching database engines](#switching-database-engines))
> or mount a volume for the SQLite file.

---

## Environment variables

All settings are read from environment variables (or a local `.env` file) via
`pydantic-settings` in `app/config.py`. Copy `.env.example` to `.env` and adjust
the values. **Never commit your real `.env`.**

| Variable | Description | Default | Production recommendation |
| --- | --- | --- | --- |
| `APP_NAME` | Human-readable application / brand name shown in the UI and footer. | `Royal Cable Connection Center` | Your brand name (optional to change). |
| `ENVIRONMENT` | Runtime environment: `development` or `production`. | `development` | `production` |
| `DEBUG` | Enables verbose errors and development-friendly behaviour. | `true` | `false` |
| `SECRET_KEY` | Secret used to sign session cookies and CSRF tokens. | `change-me-to-a-long-random-string` | A long, unique random string (see below). **Must be changed.** |
| `DATABASE_URL` | SQLAlchemy database connection URL. | `sqlite:///./cable.db` | A persistent server database, e.g. PostgreSQL. |
| `SESSION_HTTPS_ONLY` | Marks the session cookie as secure (HTTPS only). | `false` | `true` (when served over HTTPS). |
| `SESSION_MAX_AGE` | Session lifetime, in seconds. | `1209600` (14 days) | Keep or shorten per your policy. |
| `HOST` | Host/address used by the convenience runner. | `127.0.0.1` | `0.0.0.0` when run in a container or behind a proxy. |
| `PORT` | Port used by the convenience runner. | `8000` | `8000` (or as required by your platform). |

Generate a strong `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

---

## Production checklist

Before exposing the app to the internet, confirm each of the following:

- [ ] **`ENVIRONMENT=production`** — switches the app to production behaviour.
- [ ] **`DEBUG=false`** — disables verbose error output. Custom 404/403/500 pages
      are served instead of stack traces.
- [ ] **Strong `SECRET_KEY`** — a long, unique random value generated with
      `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Rotating
      this value invalidates existing sessions and CSRF tokens.
- [ ] **`SESSION_HTTPS_ONLY=true`** — only send the session cookie over HTTPS.
- [ ] **Persistent `DATABASE_URL`** — point at a managed/persistent database.
      PostgreSQL is recommended (e.g. `postgresql+psycopg://...`).
- [ ] **Serve behind HTTPS** — terminate TLS at a reverse proxy such as nginx
      (or your platform's load balancer) and forward to the app.
- [ ] **Run with multiple workers** — use Uvicorn workers sized to your host.

Example production server command (bind to all interfaces, 4 workers):

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Tune `--workers` to your CPU count and memory. You can also run Uvicorn workers
under Gunicorn if your platform prefers a process manager:

```bash
gunicorn app.main:app -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 --workers 4
```

### Example nginx reverse proxy

A minimal nginx site that terminates HTTPS and proxies to the app:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.example;

    # ssl_certificate / ssl_certificate_key configured here

    location / {
        proxy_pass         http://127.0.0.1:8000;
        proxy_set_header   Host              $host;
        proxy_set_header   X-Real-IP         $remote_addr;
        proxy_set_header   X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
    }
}
```

With TLS terminated at the proxy and `SESSION_HTTPS_ONLY=true`, session cookies
are only transmitted over secure connections.

---

## Switching database engines

The database is configured entirely through the `DATABASE_URL` SQLAlchemy URL —
no code changes are required to switch engines. Install the matching driver and
set the URL.

| Engine | `DATABASE_URL` example | Extra driver to install |
| --- | --- | --- |
| SQLite (default) | `sqlite:///./cable.db` | None (built in). |
| PostgreSQL | `postgresql+psycopg://user:pass@localhost:5432/cable` | `psycopg` |
| MySQL | `mysql+pymysql://user:pass@localhost:3306/cable` | `pymysql` |

Install the driver into the same environment as the app, for example:

```bash
# PostgreSQL
pip install psycopg

# MySQL
pip install pymysql
```

Then set `DATABASE_URL` in your `.env` (or platform environment) and restart the
app. The schema is created automatically on startup via `init_db()`, so the
target database simply needs to exist and be reachable.

> [!TIP]
> For PostgreSQL, prefer a managed/persistent instance so your data survives
> deploys and container restarts.

---

## Platform notes

The app is a standard ASGI application, so any host that can run Python 3.10+ or
a container will work. General guidance per platform:

### Render

- Deploy as a **Web Service** from the repository.
- Build: `pip install -r requirements.txt`.
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Set environment variables in the dashboard (`ENVIRONMENT=production`,
  `DEBUG=false`, a strong `SECRET_KEY`, `SESSION_HTTPS_ONLY=true`, and a
  `DATABASE_URL` pointing at a managed PostgreSQL instance).

### Railway

- Deploy from the repository (Railway can build the included `Dockerfile`).
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Add a PostgreSQL plugin and use its connection string as `DATABASE_URL`
  (use the `postgresql+psycopg://...` form).
- Configure the production environment variables in the project settings.

### Fly.io

- The included `Dockerfile` works with `fly launch` / `fly deploy`.
- Ensure the internal service listens on `0.0.0.0:8000`.
- Set secrets with `fly secrets set SECRET_KEY=... ENVIRONMENT=production DEBUG=false SESSION_HTTPS_ONLY=true DATABASE_URL=...`.
- Attach a Fly Postgres database for persistence.

### VPS (Uvicorn behind nginx)

- Install Python 3.10+, create a virtualenv, and install the app.
- Run Uvicorn with multiple workers (see the production command above), managed
  by a process supervisor such as `systemd`.
- Put nginx in front to terminate HTTPS and proxy to the app (see the example
  above), and use PostgreSQL for the database.

In every case, apply the [production checklist](#production-checklist):
`ENVIRONMENT=production`, `DEBUG=false`, a strong `SECRET_KEY`,
`SESSION_HTTPS_ONLY=true` behind HTTPS, and a persistent `DATABASE_URL`.

---

## Optional hardening: compiling Tailwind

By default the UI loads **Tailwind CSS via CDN**, which is convenient but
requires a Content-Security-Policy that allows the CDN. As optional hardening,
you can compile Tailwind to a local stylesheet and serve it from
`app/static/`, then tighten the CSP in the security-headers middleware to drop
the external CDN source.

This is purely optional — the app ships with a working CSP out of the box. It is
a defense-in-depth step for deployments that want a stricter, self-hosted asset
policy.
