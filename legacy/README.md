# Legacy (Class XII Original Project)

This folder preserves the **original, unmodified Class XII Python project** that the
[Cable Connection Management System](../README.md) was refactored from. It is kept
purely for historical reference and backward-compatibility, so the project's origins
remain visible alongside the modern application at the repository root.

## Contents

| File | Description |
| --- | --- |
| `CABLE2 NEW (CREATE CODE).py` | Original "create" console script |
| `CABLE2 NEW (USE CODE).py` | Original "use" console script |
| `CABLE2 NEW CREATE(LOGIN).py` | Original create flow with login |
| `CABLE2 NEW USE(LOGIN).py` | Original use flow with login |
| `AKHIL PROJECT DOCUMENTATION.docx` | Original project write-up / documentation |

## What they did

These four scripts implemented a text-based **console menu over a MySQL database**
using raw `mysql.connector`. They let the user manage records across the original
tables:

- `customer_profile`
- `maintainance`
- `suggestion`
- `user_accounts`

Each script is largely a duplicate of the others, with minor variations in the
create/use and login flows.

## Do NOT use these scripts

> [!WARNING]
> The files in this folder are retained for **historical reference only**. Do not run
> them or build on them.

They contain serious problems that were intentionally fixed in the modern rewrite:

- **SQL injection** — user input is concatenated directly into SQL queries.
- **Plaintext passwords** — credentials are stored and compared without hashing.
- **Hardcoded credentials** — database connection details are embedded in the source.

All of these issues are resolved in the current application, which uses the
SQLAlchemy 2.0 ORM (parameterized queries), bcrypt password hashing, CSRF protection,
session cookies, and environment-based configuration.

## Use the current application instead

To run the maintained, secure version of this project, follow the setup instructions
in the **[root README](../README.md)**.
