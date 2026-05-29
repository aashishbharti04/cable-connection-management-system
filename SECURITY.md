# Security Policy

Thank you for helping keep the **Cable Connection Management System** ("Royal Cable Connection Center") and its users safe. This document describes which versions receive security updates, how to report a vulnerability privately, and the concrete security measures built into the project.

## Supported Versions

Security fixes are provided for the following releases:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

The `1.0.x` line is the current supported release. Older pre-release versions and the original Class XII console scripts preserved in `legacy/` are **not** maintained and should never be used in production — they are kept solely for historical reference and intentionally contain the insecure patterns (raw SQL, plaintext passwords) that this project was built to replace.

## Reporting a Vulnerability

Please **do not** open a public GitHub issue, pull request, or discussion for security vulnerabilities. Public disclosure before a fix is available puts users at risk.

Instead, report it privately by email:

- **Email:** aashish@marketdoctorsonline.com
- **Subject:** `SECURITY: Cable Connection Management System`

When reporting, please include as much of the following as you can:

- A description of the vulnerability and its potential impact.
- The affected version (e.g. `1.0.0`) and environment.
- Step-by-step instructions to reproduce the issue.
- Any proof-of-concept code, logs, or screenshots.
- Suggested remediation, if you have one.

### Expected Response Time

| Stage                     | Target                       |
| ------------------------- | ---------------------------- |
| Acknowledgement of report | Within **3 business days**   |
| Initial assessment        | Within **7 business days**   |
| Fix or mitigation plan    | Communicated after triage    |

We will keep you informed of progress throughout the process.

### Disclosure Process

1. You report the vulnerability privately by email.
2. We acknowledge receipt and begin triage.
3. We confirm the issue, determine its severity, and develop a fix.
4. We prepare a patched release on the supported `1.0.x` line.
5. We coordinate a disclosure timeline with you. We aim to publish a fix and advisory promptly, and we will credit you for the discovery unless you prefer to remain anonymous.
6. Public details are disclosed only **after** a fix is available, so users can update before the issue becomes widely known.

We ask that you give us a reasonable opportunity to address the issue before any public disclosure.

## Security Measures in This Project

This application is a deliberate, security-focused refactor of an insecure console project. The following protections are built in:

### Password Hashing (bcrypt)

User passwords are **never stored in plaintext**. They are hashed with **bcrypt** (see `app/security.py`) and only the hash is persisted in `User.password_hash`. Authentication verifies a submitted password against the stored hash. This replaces the original project's plaintext password storage. Note that login is performed by **username**, not by password value as in the original scripts.

### Signed, HttpOnly, SameSite Session Cookies

Sessions use Starlette's `SessionMiddleware` backed by **itsdangerous**, producing **signed** session cookies that cannot be tampered with by clients. Cookies are configured as **HttpOnly** (inaccessible to JavaScript) and **SameSite** (mitigating cross-site request forgery via cookies). The signing key comes from `SECRET_KEY`, and cookie lifetime is controlled by `SESSION_MAX_AGE`. In production behind HTTPS, set `SESSION_HTTPS_ONLY=true` so the cookie is sent only over secure connections.

### CSRF Protection on All Forms

Every **state-changing form** carries a CSRF token. Tokens are generated and validated in `app/security.py`, with helpers `ensure_csrf_token` and `verify_csrf` in `app/dependencies.py`. Requests that mutate data are rejected if the token is missing or invalid.

### Parameterized Queries via SQLAlchemy ORM

All database access goes through the **SQLAlchemy 2.0 ORM** in the service layer (`app/services/`). There is **no string-built SQL** anywhere in the application — queries are parameterized by the ORM, which prevents SQL injection. This directly fixes the injection vulnerabilities present in the original `mysql.connector` scripts. The test suite includes an explicit test confirming that a SQL-injection payload is stored as a literal string rather than executed (see `tests/test_security.py`).

### Input Validation (Pydantic v2)

Incoming data is validated with **Pydantic v2** schemas in `app/schemas/`, and application configuration is validated with **pydantic-settings** in `app/config.py`. Malformed input is rejected before it reaches business logic or the database.

### Security Headers and Content Security Policy

A security-headers middleware (configured in `app/main.py`) sets defensive HTTP response headers, including:

- **Content-Security-Policy (CSP)**
- **X-Frame-Options: DENY** (clickjacking protection)
- **X-Content-Type-Options: nosniff**
- **Referrer-Policy**

### Secrets via Environment Variables

Sensitive configuration — including `SECRET_KEY` and `DATABASE_URL` — is supplied through **environment variables** (loaded from a local `.env` file via pydantic-settings). Secrets are **never committed** to the repository; `.env.example` ships with placeholders only. Generate a strong secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## A Note on the Tailwind CDN and CSP

The UI currently loads **Tailwind CSS via CDN**. Because the CDN approach relies on inline styles/scripts at runtime, it requires a **relaxed Content-Security-Policy** to function. This is acceptable for development and demos but is weaker than ideal for production.

**Recommendation for hardened production:** compile Tailwind to a static CSS asset (served from `app/static/`) instead of using the CDN. This lets you tighten the CSP — removing the allowances needed by the CDN — for a stronger security posture in production deployments.

## Production Hardening Checklist

When deploying, also ensure:

- `ENVIRONMENT=production` and `DEBUG=false`
- A strong, unique `SECRET_KEY`
- `SESSION_HTTPS_ONLY=true` behind HTTPS
- A persistent `DATABASE_URL` (PostgreSQL recommended)
- Tailwind compiled locally and a tightened CSP (see note above)

---

For non-security questions, see the project README. For security reports, email **aashish@marketdoctorsonline.com**.
